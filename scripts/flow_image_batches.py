"""Persistent, sequential orchestration for approved Google Flow still-image plans.

This module does not implement the Flow protocol. The Codex MCP adapter supplies
submit/wait/download callables; all provider calls are injectable for safe tests.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable

from CORE.documentary_core.whisperx_gate import make_whisperx_reference, validate_whisperx_package, validate_whisperx_reference

MAX_BATCH_SIZE = 20
SCENE_RE = re.compile(r"^SCENE\s+(?P<id>[A-Za-z0-9_-]+)\s+-\s(?P<prompt>.+)$")
FINAL_INSTRUCTION = "Rename all generated images sequentially in the exact scene order, using the scene ID in each filename. Do not omit, duplicate, reorder, or leave any generated image unidentified."
MOTION = {"HOLD", "PROCEDURAL_2D", "PARALLAX_2_5D", "BLENDER_3D", "HYBRID", "IMAGE_TO_VIDEO"}
GLOBAL_DOSSIERS_MODELS = {"ARCHIVAL_INVESTIGATION", "CARTOGRAPHIC_EDITORIAL", "PAPER_COLLAGE_DOCUMENTARY", "MIXED_MEDIA_MOTION_GRAPHICS", "CINEMATIC_PAPER_DIORAMA"}
STATES = {"PENDING", "SUBMITTED", "GENERATING", "COMPLETED", "DOWNLOADED", "VALIDATED", "FAILED", "NEEDS_REVIEW"}


@dataclass
class Scene:
    episode_id: str
    scene_id: str
    asset_id: str
    sequence: int
    prompt: str
    asset_role: str
    visual_model_id: str
    aspect_ratio: str | None = None


def parse_insert_all_scenes(text: str, episode_id: str, scene_metadata: dict[str, dict[str, Any]]) -> list[Scene]:
    """Parse the canonical editorial block; metadata supplies project-owned IDs/roles."""
    lines = text.strip().splitlines()
    if not lines or lines[0].strip() != "INSERT ALL SCENES":
        raise ValueError("Expected canonical INSERT ALL SCENES header")
    rows: list[tuple[str, str]] = []
    has_rename_instruction = False
    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        if line == FINAL_INSTRUCTION:
            has_rename_instruction = True
            continue
        match = SCENE_RE.fullmatch(line)
        if not match:
            raise ValueError(f"Unrecognized INSERT ALL SCENES line: {line[:80]}")
        rows.append((match.group("id"), match.group("prompt")))
    if not rows:
        raise ValueError("No scenes found")
    if not has_rename_instruction:
        raise ValueError("Canonical final sequential rename instruction is required")
    result = []
    seen: set[str] = set()
    for sequence, (scene_id, prompt) in enumerate(rows, 1):
        if scene_id in seen:
            raise ValueError(f"Duplicate scene id: {scene_id}")
        seen.add(scene_id)
        meta = scene_metadata.get(scene_id)
        if not meta or not meta.get("asset_id") or not meta.get("asset_role") or not meta.get("visual_model_id"):
            raise ValueError(f"Missing asset_id, asset_role or locked visual_model_id for {scene_id}")
        if not prompt:
            raise ValueError(f"Empty prompt for {scene_id}")
        result.append(Scene(episode_id, scene_id, str(meta["asset_id"]), sequence, prompt,
                            str(meta["asset_role"]), str(meta["visual_model_id"]), meta.get("aspect_ratio")))
    if set(scene_metadata) != seen:
        raise ValueError("Scene metadata IDs do not exactly match the editorial block")
    if len({scene.visual_model_id for scene in result}) != 1:
        raise ValueError("Episode visual model must remain locked across all scenes")
    if result[0].visual_model_id not in GLOBAL_DOSSIERS_MODELS:
        raise ValueError("Episode visual_model_id is not in the locked Global Dossiers catalog")
    return result


def make_batches(scenes: list[Scene], limit: int = MAX_BATCH_SIZE, provider_limit: int = 100) -> list[list[Scene]]:
    if not 1 <= limit <= MAX_BATCH_SIZE:
        raise ValueError("Operational batch limit must be between 1 and 20")
    actual = min(limit, provider_limit)
    if actual < 1:
        raise ValueError("Provider does not accept any scenes per call")
    return [scenes[i:i + actual] for i in range(0, len(scenes), actual)]


def flow_request(project: str, scenes: Iterable[Scene], model: str) -> dict[str, Any]:
    if not model or "nano banana" not in model.casefold():
        raise ValueError("A confirmed Nano Banana model label is required")
    prepared = []
    for s in scenes:
        item = {"prompt": s.prompt, "type": "image", "model": model,
                "variants": 1, "max_credits": 0, "retries": 0, "download_quality": "original"}
        if s.aspect_ratio:
            if s.aspect_ratio not in {"16:9", "9:16", "1:1", "4:3", "3:4"}:
                raise ValueError(f"Unsupported Flow aspect_ratio for {s.scene_id}")
            item["aspect_ratio"] = s.aspect_ratio
        prepared.append(item)
    return {"project": project, "scenes": prepared}


def _atomic_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name, suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush(); os.fsync(f.fileno())
        os.replace(temp_name, path)
    except Exception:
        Path(temp_name).unlink(missing_ok=True)
        raise


def load_journal(path: Path, episode_id: str, scenes: list[Scene]) -> dict[str, Any]:
    if path.exists():
        state = json.loads(path.read_text(encoding="utf-8"))
        if state.get("episode_id") != episode_id:
            raise ValueError("Journal belongs to another episode")
        known = {s.scene_id: s for s in scenes}
        if {row.get("scene_id") for row in state.get("scenes", [])} != set(known):
            raise ValueError("Journal scene set differs from the source plan")
        for row in state["scenes"]:
            expected = known[row["scene_id"]]
            if any(row.get(key) != getattr(expected, key) for key in ("prompt", "asset_id", "asset_role", "visual_model_id", "aspect_ratio")):
                raise ValueError("Journal scene identity/prompt differs from source plan")
        return state
    state = {"schema_version": "1.0.0", "episode_id": episode_id, "created_at": datetime.now(timezone.utc).isoformat(),
             "scenes": [{**asdict(s), "batch_id": None, "job_id": None, "request_state": "PENDING",
                         "download_state": "PENDING", "file_path": None, "sha256": None,
                         "provider_model": None, "provider_prompt": None,
                         "provider_created_at": None, "credits_reported": None} for s in scenes]}
    _atomic_json(path, state)
    return state


def _scenes_from_journal(state: dict[str, Any]) -> list[Scene]:
    fields = {"episode_id", "scene_id", "asset_id", "sequence", "prompt", "asset_role", "visual_model_id", "aspect_ratio"}
    return [Scene(**{key: row[key] for key in fields if key in row}) for row in state["scenes"]]


def initialize_bridge(input_path: Path, metadata_path: Path, journal_path: Path, *, episode_id: str,
                      output_dir: Path, inventory_dir: Path, model: str, batch_size: int = 20,
                      batch_sizes: list[int] | None = None, episode_root: Path | None = None,
                      whisperx_package: Path | None = None) -> dict[str, Any]:
    """Create/reopen durable state before any MCP submission."""
    if episode_root is None or whisperx_package is None:
        raise ValueError("Phase B image generation requires episode_root and an approved WhisperX package")
    gate = validate_whisperx_package(whisperx_package, episode_root, expected_episode_id=episode_id)
    if not gate.accepted:
        raise ValueError("WhisperX gate blocks Flow image generation: " + "; ".join(gate.errors))
    package_rel = Path(whisperx_package).resolve().relative_to(Path(episode_root).resolve()).as_posix()
    whisperx_ref = make_whisperx_reference(gate, package_rel)
    source = input_path.read_text(encoding="utf-8")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    scenes = parse_insert_all_scenes(source, episode_id, metadata)
    if batch_sizes is None:
        batches = make_batches(scenes, batch_size)
        actual_sizes = [len(batch) for batch in batches]
    else:
        if not batch_sizes or any(not isinstance(size, int) or size < 1 or size > MAX_BATCH_SIZE for size in batch_sizes):
            raise ValueError("Every explicit batch size must be between 1 and 20")
        if sum(batch_sizes) != len(scenes):
            raise ValueError("Explicit batch sizes must cover every scene exactly once")
        actual_sizes = list(batch_sizes)
    state = load_journal(journal_path, episode_id, scenes)
    config = {"batch_size": batch_size, "batch_sizes": actual_sizes, "model": model, "output_dir": str(output_dir),
              "inventory_dir": str(inventory_dir),
              "source_block_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
              "episode_root": str(Path(episode_root).resolve()), "whisperx_alignment": whisperx_ref}
    if "bridge" in state and state["bridge"] != config:
        raise ValueError("Journal bridge configuration differs from its original plan")
    if state.get("source_block_sha256") and state["source_block_sha256"] != config["source_block_sha256"]:
        raise ValueError("The original INSERT ALL SCENES block changed since journal initialization")
    state["source_block_sha256"] = config["source_block_sha256"]
    state["bridge"] = config
    state["batch_count"] = len(actual_sizes)
    _atomic_json(journal_path, state)
    return state


def _batch_rows(state: dict[str, Any], batch_number: int) -> tuple[list[Scene], list[dict[str, Any]]]:
    if not 1 <= batch_number <= state.get("batch_count", 0):
        raise ValueError("batch_number is outside the initialized plan")
    sizes = state["bridge"]["batch_sizes"]
    scenes = _scenes_from_journal(state)
    start = sum(sizes[:batch_number - 1])
    batch = scenes[start:start + sizes[batch_number - 1]]
    rows = {r["scene_id"]: r for r in state["scenes"]}
    return batch, [rows[s.scene_id] for s in batch]


def prepare_mcp_batch(journal_path: Path, batch_number: int) -> dict[str, Any]:
    """Persist SUBMITTING before emitting arguments for the Codex MCP call."""
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    bridge = state.get("bridge", {})
    gate = validate_whisperx_reference(bridge.get("whisperx_alignment"), bridge.get("episode_root", ""),
                                       episode_id=state.get("episode_id", ""))
    if not gate.accepted:
        raise RuntimeError("WhisperX gate blocks Flow submission: " + "; ".join(gate.errors))
    batch, rows = _batch_rows(state, batch_number)
    if batch_number > 1:
        prior_count = sum(state["bridge"]["batch_sizes"][:batch_number - 1])
        prior = state["scenes"][:prior_count]
        if any(r["request_state"] != "VALIDATED" for r in prior):
            raise RuntimeError("Earlier batch is not fully validated; do not start the next batch")
    if all(r["request_state"] in {"SUBMITTED", "GENERATING", "COMPLETED", "VALIDATED"} for r in rows):
        raise RuntimeError("Batch already submitted; resume by job IDs instead of preparing a new request")
    if any(r["request_state"] != "PENDING" for r in rows):
        raise RuntimeError("Batch contains a failed or ambiguous state; operator reconciliation is required")
    batch_id = f"{state['episode_id']}-B{batch_number:03d}"
    project = f"{state['episode_id']}_{batch_id}"
    for row in rows:
        row.update(batch_id=batch_id, batch_project=project, request_state="SUBMITTING")
    _atomic_json(journal_path, state)
    return flow_request(project, batch, state["bridge"]["model"])


def confirm_not_submitted(journal_path: Path, batch_number: int, reason: str) -> dict[str, Any]:
    """Release a prepared batch only when evidence proves no MCP call was made."""
    if not reason.strip(): raise ValueError("A concrete evidence note is required")
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    _, rows = _batch_rows(state, batch_number)
    if not rows or any(r["request_state"] != "SUBMITTING" or r.get("job_id") for r in rows):
        raise RuntimeError("Only an all-SUBMITTING batch with no recorded job IDs can be released")
    state.setdefault("bridge_events", []).append({"at": datetime.now(timezone.utc).isoformat(),
        "event": "CONFIRMED_NOT_SUBMITTED", "batch_number": batch_number, "reason": reason.strip()})
    for row in rows: row["request_state"] = "PENDING"
    _atomic_json(journal_path, state)
    return state


def _response_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def record_mcp_submission(journal_path: Path, batch_number: int, response: Any,
                          evidence_source: str = "flow_generate_response") -> dict[str, Any]:
    """Persist actual flow_generate response; never infer jobs from response order."""
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    batch, rows = _batch_rows(state, batch_number)
    try:
        jobs = _extract_jobs(response)
        if len(jobs) != len(batch):
            raise ValueError("flow_generate returned an unexpected number of jobs")
        mapping = _match_jobs(batch, jobs)
        for scene, row in zip(batch, rows):
            job = mapping[scene.scene_id]
            credits = job.get("credits")
            if isinstance(credits, (int, float)) and credits > 0:
                row["request_state"] = "NEEDS_REVIEW"
                raise RuntimeError("Flow reported positive credits; stopping this batch")
            model = job.get("model")
            if model and model.casefold() != state["bridge"]["model"].casefold():
                row["request_state"] = "NEEDS_REVIEW"
                raise RuntimeError("Flow job model differs from the confirmed Nano Banana model")
            status = job.get("status")
            if status and status not in {"queued", "running", "done"}:
                row.update(request_state="NEEDS_REVIEW", provider_status=status, provider_note=job.get("note"))
                raise RuntimeError(f"Flow returned an unsupported/non-success job state: {status}")
            row.update(job_id=job["id"], request_state="SUBMITTED", provider_model=model or state["bridge"]["model"],
                       provider_prompt=job.get("prompt"), provider_created_at=job.get("created_at"),
                       credits_reported=credits, provider_files=job.get("files", []), provider_note=job.get("note"),
                       submission_evidence_source=evidence_source)
    except Exception:
        for row in rows:
            if row["request_state"] == "SUBMITTING": row["request_state"] = "NEEDS_REVIEW"
        _atomic_json(journal_path, state)
        raise
    _atomic_json(journal_path, state)
    return state


def wait_request(journal_path: Path, batch_number: int) -> dict[str, Any]:
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    _, rows = _batch_rows(state, batch_number)
    ids = [r["job_id"] for r in rows if r["request_state"] in {"SUBMITTED", "GENERATING"} and r.get("job_id")]
    if not ids:
        if all(r["request_state"] in {"COMPLETED", "VALIDATED"} for r in rows):
            return {"finished": True, "job_ids": []}
        raise RuntimeError("No resumable job IDs; inspect journal state")
    return {"job_ids": ids, "timeout_seconds": 35}


def record_mcp_wait(journal_path: Path, batch_number: int, response: Any) -> dict[str, Any]:
    """Persist one actual flow_wait response, including partial and still-running results."""
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    _, rows = _batch_rows(state, batch_number)
    jobs = _extract_results(response)
    known = {r["job_id"]: r for r in rows if r.get("job_id")}
    for job in jobs:
        job_id = job.get("id")
        if job_id not in known:
            raise ValueError("flow_wait returned a job ID outside this batch")
        row = known[job_id]
        status = job.get("status")
        if status == "failed": row["request_state"] = "FAILED"
        elif status == "done": row["request_state"] = "COMPLETED"
        elif status in {"queued", "running"}: row["request_state"] = "GENERATING"
        else: row["request_state"] = "NEEDS_REVIEW"
        credits = job.get("credits")
        if isinstance(credits, (int, float)) and credits > 0:
            row["request_state"] = "NEEDS_REVIEW"
        model = job.get("model")
        if model and model.casefold() != state["bridge"]["model"].casefold():
            row["request_state"] = "NEEDS_REVIEW"
        if status not in {"failed", "done", "queued", "running"}:
            row["request_state"] = "NEEDS_REVIEW"
        row.update(provider_prompt=job.get("prompt", row.get("provider_prompt")),
                   provider_model=model or row.get("provider_model"),
                   provider_created_at=job.get("created_at", row.get("provider_created_at")),
                   credits_reported=credits if credits is not None else row.get("credits_reported"),
                   provider_note=job.get("note", row.get("provider_note")))
        if isinstance(job.get("files"), list) and job["files"]:
            row["provider_files"] = job["files"]
    _atomic_json(journal_path, state)
    if any(r["request_state"] in {"FAILED", "NEEDS_REVIEW"} for r in rows):
        raise RuntimeError("Batch has failed or ambiguous jobs; stop and inspect the persisted journal")
    return state


def finalize_mcp_batch(journal_path: Path, batch_number: int) -> dict[str, Any]:
    """Validate/copy/hash and register completed images from actual provider paths."""
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    batch, rows = _batch_rows(state, batch_number)
    output = Path(state["bridge"]["output_dir"])
    inventory = Path(state["bridge"]["inventory_dir"])
    import sys
    repo_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repo_root / "ASSET_INTELLIGENCE"))
    import asset_intelligence as ai
    for scene, row in zip(batch, rows):
        if row["request_state"] == "VALIDATED": continue
        if row["request_state"] != "COMPLETED":
            raise RuntimeError(f"Scene is not completed: {scene.scene_id}")
        paths = row.get("provider_files", [])
        if len(paths) != 1 or not Path(paths[0]).is_file():
            raise RuntimeError(f"No unique local image path from provider for {scene.scene_id}; use flow_assets/flow_download recovery")
        source = Path(paths[0]); info = inspect_image(source)
        target = output / final_name(scene, info["format"])
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and sha256_file(target) != info["sha256"]:
            raise FileExistsError(f"Refusing to overwrite a different file: {target}")
        if not target.exists(): shutil.copy2(source, target)
        copied = inspect_image(target)
        if copied["sha256"] != info["sha256"]: raise IOError("SHA-256 changed while copying")
        row.update(file_path=str(target), sha256=copied["sha256"], format=copied["format"], width=copied["width"],
                   height=copied["height"], size_bytes=copied["size_bytes"], download_state="DOWNLOADED",
                   request_state="VALIDATED", registration_state="PENDING")
        _atomic_json(journal_path, state)
        ai.append_generated_image(inventory, target, episode_id=None, scene_id=scene.scene_id, asset_id=scene.asset_id,
            prompt=scene.prompt, provider="google_flow", tool="flow_generate", job_id=row["job_id"],
            model=row.get("provider_model"), provider_generated_at=row.get("provider_created_at"),
            credits_reported=row.get("credits_reported"), generation_parameters={"type":"image", "variants":1,
            "max_credits":0, "retries":0, "download_quality":"original"})
        row["registration_state"] = "REGISTERED"
        _atomic_json(journal_path, state)
    write_image_manifest(state, output / "image_generation_manifest.csv")
    return state


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_image(path: Path) -> dict[str, Any]:
    try:
        from PIL import Image
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            width, height, fmt = image.width, image.height, image.format
    except ImportError as exc:
        raise RuntimeError("Pillow is required for image validation") from exc
    return {"format": fmt.lower(), "width": width, "height": height, "size_bytes": path.stat().st_size, "sha256": sha256_file(path)}


def final_name(scene: Scene, image_format: str) -> str:
    extension = {"jpeg": "jpg", "jpg": "jpg", "png": "png", "webp": "webp"}.get(image_format.casefold())
    if not extension:
        raise ValueError(f"Unsupported real image format: {image_format}")
    safe_episode = re.sub(r"[^A-Za-z0-9_-]", "_", scene.episode_id)
    safe_scene = re.sub(r"[^A-Za-z0-9_-]", "_", scene.scene_id)
    safe_role = re.sub(r"[^A-Za-z0-9_-]", "_", scene.asset_role)
    return f"GD_{safe_episode}_{safe_scene}_{safe_role}_v001.{extension}"


class FlowBatchOrchestrator:
    """Sequential MCP workflow; uncertain submission is never retried automatically."""
    def __init__(self, journal_path: Path, output_dir: Path, submit: Callable[..., Any],
                 wait: Callable[..., Any], download: Callable[..., Any], model: str,
                 register_asset: Callable[[Scene, Path, dict[str, Any]], Any] | None = None,
                 episode_root: Path | None = None, whisperx_package: Path | None = None):
        self.journal_path, self.output_dir = journal_path, output_dir
        self.submit, self.wait, self.download, self.model = submit, wait, download, model
        self.register_asset = register_asset
        self.episode_root, self.whisperx_package = episode_root, whisperx_package

    def run(self, episode_id: str, scenes: list[Scene], batch_size: int = 20, provider_limit: int = 100) -> dict[str, Any]:
        if self.episode_root is None or self.whisperx_package is None:
            raise RuntimeError("Phase B image generation requires an approved WhisperX package")
        gate = validate_whisperx_package(self.whisperx_package, self.episode_root, expected_episode_id=episode_id)
        if not gate.accepted:
            raise RuntimeError("WhisperX gate blocks Flow submission: " + "; ".join(gate.errors))
        state = load_journal(self.journal_path, episode_id, scenes)
        if len({s.visual_model_id for s in scenes}) != 1 or any(s.episode_id != episode_id for s in scenes):
            raise ValueError("Scenes must belong to one episode with one locked visual model")
        rows = {r["scene_id"]: r for r in state["scenes"]}
        for batch_number, batch in enumerate(make_batches(scenes, batch_size, provider_limit), 1):
            batch_id = f"{episode_id}-B{batch_number:03d}"
            failed_prior = [s.scene_id for s in batch if rows[s.scene_id]["request_state"] == "FAILED"]
            if failed_prior:
                raise RuntimeError(f"Previously failed Flow jobs require explicit operator review: {failed_prior}")
            pending = [s for s in batch if rows[s.scene_id]["request_state"] == "PENDING"]
            ambiguous = [s for s in batch if rows[s.scene_id]["request_state"] in {"SUBMITTING", "NEEDS_REVIEW"}]
            if ambiguous:
                raise RuntimeError(f"Ambiguous prior submission; reconcile manually: {[s.scene_id for s in ambiguous]}")
            if pending:
                for s in pending:
                    row = rows[s.scene_id]; row.update(batch_id=batch_id, batch_project=f"{episode_id}_{batch_id}", request_state="SUBMITTING")
                _atomic_json(self.journal_path, state)
                request = flow_request(f"{episode_id}_{batch_id}", pending, self.model)
                try:
                    response = self.submit(**request)
                    jobs = _extract_jobs(response)
                    if len(jobs) != len(pending):
                        raise ValueError("Provider returned a different job count")
                    assignments = _match_jobs(pending, jobs)
                    for s in pending:
                        job = assignments[s.scene_id]
                        rows[s.scene_id].update(job_id=job["id"], request_state="SUBMITTED", provider_model=job.get("model", self.model),
                                                provider_created_at=job.get("created_at"), credits_reported=job.get("credits"))
                    _atomic_json(self.journal_path, state)
                except Exception:
                    for s in pending:
                        if rows[s.scene_id]["request_state"] == "SUBMITTING":
                            rows[s.scene_id]["request_state"] = "NEEDS_REVIEW"
                    _atomic_json(self.journal_path, state)
                    raise
            jobs_to_wait = [rows[s.scene_id]["job_id"] for s in batch if rows[s.scene_id]["request_state"] in {"SUBMITTED", "GENERATING", "COMPLETED"}]
            if jobs_to_wait:
                result = self.wait(job_ids=jobs_to_wait)
                results = _extract_results(result)
                by_job = {r["id"]: r for r in results if r.get("id")}
                for s in batch:
                    row = rows[s.scene_id]
                    if row["job_id"] and row["job_id"] in by_job:
                        job = by_job[row["job_id"]]
                        status = job.get("status")
                        row["request_state"] = "COMPLETED" if status == "done" else "FAILED" if status == "failed" else "GENERATING"
                        row["credits_reported"] = job.get("credits", row["credits_reported"])
                        row["provider_model"] = job.get("model", row["provider_model"])
                        row["provider_prompt"] = job.get("prompt", row.get("provider_prompt"))
                        row["provider_created_at"] = job.get("created_at", row["provider_created_at"])
                        row["provider_files"] = job.get("files", [])
                _atomic_json(self.journal_path, state)
                failed = [s.scene_id for s in batch if rows[s.scene_id]["request_state"] == "FAILED"]
                if failed:
                    raise RuntimeError(f"Flow jobs failed; no automatic retry: {failed}")
            missing_files = [s for s in batch if rows[s.scene_id]["request_state"] == "COMPLETED"
                             and len(rows[s.scene_id].get("provider_files", [])) != 1]
            if missing_files and self.download:
                for s in missing_files:
                    row = rows[s.scene_id]
                    if row.get("download_state") in {"SUBMITTING", "NEEDS_REVIEW"}:
                        raise RuntimeError(f"Ambiguous prior download; reconcile manually: {s.scene_id}")
                    row["download_state"] = "SUBMITTING"
                    _atomic_json(self.journal_path, state)
                    try:
                        result = self.download(assets=[f"{Path(row['batch_project']).name}-scene-{batch.index(s)+1:02d}"],
                                               project=row["batch_project"], quality="original")
                        downloaded = _extract_download_paths(result)
                        if len(downloaded) == 1:
                            row["provider_files"] = downloaded
                            row["download_state"] = "DOWNLOADED"
                        else:
                            row["download_state"] = "NEEDS_REVIEW"
                            _atomic_json(self.journal_path, state)
                            raise RuntimeError(f"Flow did not return one file for {s.scene_id}")
                        _atomic_json(self.journal_path, state)
                    except Exception:
                        if row["download_state"] == "SUBMITTING": row["download_state"] = "NEEDS_REVIEW"
                        _atomic_json(self.journal_path, state)
                        raise
            for s in batch:
                row = rows[s.scene_id]
                if row["request_state"] == "VALIDATED":
                    if row.get("registration_state") == "NEEDS_REVIEW":
                        raise RuntimeError(f"Asset registration needs manual reconciliation: {s.scene_id}")
                    if self.register_asset and row.get("registration_state") == "PENDING":
                        try:
                            self.register_asset(s, Path(row["file_path"]), row)
                            row["registration_state"] = "REGISTERED"
                        except Exception:
                            row["registration_state"] = "NEEDS_REVIEW"
                            _atomic_json(self.journal_path, state)
                            raise
                        _atomic_json(self.journal_path, state)
                    continue
                if row["request_state"] != "COMPLETED":
                    continue
                paths = row.get("provider_files", [])
                if len(paths) != 1 or not Path(paths[0]).is_file():
                    row["download_state"] = "NEEDS_REVIEW"; row["request_state"] = "NEEDS_REVIEW"
                    _atomic_json(self.journal_path, state)
                    raise RuntimeError(f"Unambiguous single image file missing for {s.scene_id}")
                src = Path(paths[0]); info = inspect_image(src); target = self.output_dir / final_name(s, info["format"])
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    if sha256_file(target) != info["sha256"]:
                        raise FileExistsError(f"Refusing to overwrite different file: {target}")
                else:
                    shutil.copy2(src, target)
                copied = inspect_image(target)
                if copied["sha256"] != info["sha256"]:
                    raise IOError("Hash changed while copying original")
                row.update(file_path=str(target), sha256=copied["sha256"], format=copied["format"], width=copied["width"],
                           height=copied["height"], size_bytes=copied["size_bytes"], download_state="DOWNLOADED", request_state="VALIDATED")
                row["registration_state"] = "PENDING" if self.register_asset else "NOT_REQUESTED"
                _atomic_json(self.journal_path, state)
                if self.register_asset:
                    try:
                        self.register_asset(s, target, row)
                        row["registration_state"] = "REGISTERED"
                    except Exception:
                        row["registration_state"] = "NEEDS_REVIEW"
                        _atomic_json(self.journal_path, state)
                        raise
                    _atomic_json(self.journal_path, state)
        return state


def _unwrap(value: Any) -> Any:
    if isinstance(value, dict):
        if value.get("isError") is True:
            raise RuntimeError("MCP tool returned isError=true")
        if isinstance(value.get("structuredContent"), dict): return value["structuredContent"]
        blocks = value.get("content")
        if isinstance(blocks, list):
            for block in blocks:
                if isinstance(block, dict) and isinstance(block.get("text"), str):
                    try: return json.loads(block["text"])
                    except json.JSONDecodeError: continue
        return value
    if hasattr(value, "content"):
        for c in value.content:
            if isinstance(getattr(c, "text", None), str):
                try: return json.loads(c.text)
                except Exception: continue
    return value


def _extract_jobs(response: Any) -> list[dict[str, Any]]:
    response = _unwrap(response)
    if isinstance(response, dict): return response.get("jobs", [])
    raise ValueError("Unrecognized Flow generate response")


def _extract_results(response: Any) -> list[dict[str, Any]]:
    response = _unwrap(response)
    if isinstance(response, dict): return response.get("jobs", response.get("results", []))
    raise ValueError("Unrecognized Flow wait response")


def _extract_download_paths(response: Any) -> list[str]:
    response = _unwrap(response)
    if isinstance(response, dict):
        values = response.get("files", response.get("paths", []))
        return [str(v.get("path") if isinstance(v, dict) else v) for v in values if isinstance(v, (str, dict))]
    return []


def _extract_assets(response: Any) -> list[dict[str, Any]]:
    response = _unwrap(response)
    if isinstance(response, list):
        assets = response
    elif isinstance(response, dict):
        assets = response.get("assets", response.get("items"))
    else:
        raise ValueError("Unrecognized flow_assets response")
    if not isinstance(assets, list): raise ValueError("flow_assets response lacks an assets list")
    normalized = []
    for item in assets:
        if not isinstance(item, dict): continue
        name = item.get("name", item.get("title"))
        if isinstance(name, str): normalized.append({**item, "title": name})
    return normalized


def record_mcp_assets(journal_path: Path, batch_number: int, response: Any) -> dict[str, Any]:
    """Persist the observed Flow asset catalog for safe recovery of missing local downloads."""
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    _, rows = _batch_rows(state, batch_number)
    assets = _extract_assets(response)
    if any(a.get("kind") not in {None, "image"} for a in assets):
        assets = [a for a in assets if a.get("kind") == "image"]
    state.setdefault("bridge", {}).setdefault("flow_assets", {})[str(batch_number)] = assets
    _atomic_json(journal_path, state)
    return state


def prepare_mcp_downloads(journal_path: Path, batch_number: int) -> list[dict[str, Any]]:
    """Build exact flow_download arguments from observed asset titles and persisted job notes."""
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    _, rows = _batch_rows(state, batch_number)
    assets = state.get("bridge", {}).get("flow_assets", {}).get(str(batch_number))
    if not isinstance(assets, list): raise RuntimeError("Call flow_assets and persist its actual response first")
    requests = []
    prepared_rows = []
    for row in rows:
        if row["request_state"] != "COMPLETED" or len(row.get("provider_files", [])) == 1: continue
        if row.get("download_state") in {"SUBMITTING", "NEEDS_REVIEW", "DOWNLOADED"}:
            raise RuntimeError(f"Download state requires reconciliation; refusing duplicate: {row['scene_id']}")
        note = row.get("provider_note", "")
        match = re.search(r"renamed in Flow to (.+)$", note)
        if not match: raise RuntimeError(f"No provider-confirmed Flow title for {row['scene_id']}")
        title = match.group(1)
        candidates = [a for a in assets if a.get("title") == title and a.get("kind", "image") == "image"]
        if len(candidates) != 1: raise RuntimeError(f"Flow title is missing or ambiguous for {row['scene_id']}")
        requests.append({"scene_id": row["scene_id"], "args": {
            "assets": [title], "project": Path(row["batch_project"]).name, "quality": "original"}})
        prepared_rows.append(row)
    for row in prepared_rows: row["download_state"] = "SUBMITTING"
    if prepared_rows: _atomic_json(journal_path, state)
    return requests


def record_mcp_download(journal_path: Path, batch_number: int, scene_id: str, response: Any) -> dict[str, Any]:
    state = json.loads(journal_path.read_text(encoding="utf-8"))
    _, rows = _batch_rows(state, batch_number)
    row = next((r for r in rows if r["scene_id"] == scene_id), None)
    if row is None or row.get("download_state") != "SUBMITTING":
        raise RuntimeError("No prepared download exists for this scene")
    try:
        paths = _extract_download_paths(response)
        if len(paths) != 1 or not Path(paths[0]).is_file():
            raise ValueError("flow_download did not return one existing local image path")
        row["provider_files"] = paths
        row["download_state"] = "DOWNLOADED"
        _atomic_json(journal_path, state)
    except Exception:
        row["download_state"] = "NEEDS_REVIEW"
        _atomic_json(journal_path, state)
        raise
    return state


def _match_jobs(scenes: list[Scene], jobs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Match by provider scene stem or exact prompt; never by completion order."""
    out: dict[str, dict[str, Any]] = {}
    unused = list(jobs)
    for s in scenes:
        stem = f"scene-{len(out)+1:02d}"
        matches = [j for j in unused if j.get("scene") == stem or j.get("file_stem") == stem]
        if not matches:
            matches = [j for j in unused if j.get("prompt") in {s.prompt, s.prompt.strip()}]
        if len(matches) != 1 or not matches[0].get("id"):
            raise ValueError(f"Cannot uniquely map provider job to {s.scene_id}")
        job = matches[0]; unused.remove(job); out[s.scene_id] = job
    if unused: raise ValueError("Provider returned unmapped jobs")
    return out


def build_animation_manifest(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        strategy = row.get("motion_strategy")
        if strategy not in MOTION: raise ValueError(f"Missing or invalid motion_strategy for {row['scene_id']}")
        rationale = row.get("narrative_rationale")
        if not rationale: raise ValueError(f"Narrative rationale is required for {row['scene_id']}")
        approved = row.get("approval_status") == "APPROVED" and row.get("approved_sha256") == row.get("sha256")
        needs_i2v = strategy == "IMAGE_TO_VIDEO"
        if needs_i2v and not approved:
            # Keep strategy visible, but do not compile any I2V prompt.
            prompt = None
        else:
            prompt = row.get("i2v_prompt") if needs_i2v else None
        if needs_i2v and approved and (not prompt or len(prompt) > 20000):
            raise ValueError(f"Approved I2V scene requires a bounded English prompt: {row['scene_id']}")
        output.append({"scene_id": row["scene_id"], "asset_id": row["asset_id"], "motion_strategy": strategy,
            "narrative_rationale": rationale, "needs_i2v": needs_i2v,
            "image_approval_status": row.get("approval_status", "PENDING_REVIEW"), "image_sha256": row.get("sha256"),
            "planned_duration_seconds": min(5, row.get("planned_duration_seconds", 5)) if needs_i2v else row.get("planned_duration_seconds"),
            "compiled_prompt": prompt if needs_i2v and approved else None})
    return output


def compile_i2v_prompts(manifest: list[dict[str, Any]]) -> str:
    blocks = []
    for row in manifest:
        if row["motion_strategy"] != "IMAGE_TO_VIDEO" or row["image_approval_status"] != "APPROVED" or not row.get("compiled_prompt"):
            continue
        if row.get("image_sha256") is None: raise ValueError("Approved base image hash is required")
        duration = row.get("planned_duration_seconds") or 5
        blocks.append(f"SCENE {row['scene_id']} | ASSET {row['asset_id']} | BASE_SHA256 {row['image_sha256']} | DURATION {min(duration, 5)}s\n{row['compiled_prompt']}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def write_image_manifest(journal: dict[str, Any], path: Path) -> None:
    fields = ["sequence", "scene_id", "asset_id", "batch_id", "job_id", "file_path", "format", "width", "height",
              "size_bytes", "sha256", "request_state", "download_state", "approval_status"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in sorted(journal["scenes"], key=lambda item: item["sequence"]):
            writer.writerow({**row, "approval_status": "PENDING_REVIEW"})


def write_animation_outputs(rows: list[dict[str, Any]], csv_path: Path, prompt_path: Path) -> list[dict[str, Any]]:
    manifest = build_animation_manifest(rows)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["scene_id", "asset_id", "motion_strategy", "narrative_rationale", "needs_i2v", "image_approval_status",
              "image_sha256", "planned_duration_seconds"]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows([{k: row[k] for k in fields} for row in manifest])
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    prompt_path.write_text(compile_i2v_prompts(manifest), encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Parse the editorial block and create/reopen the persistent journal")
    init.add_argument("input", type=Path); init.add_argument("--episode-id", required=True)
    init.add_argument("--metadata", type=Path, required=True); init.add_argument("--journal", type=Path, required=True)
    init.add_argument("--output-dir", type=Path, required=True); init.add_argument("--inventory-dir", type=Path, required=True)
    init.add_argument("--episode-root", type=Path, required=True)
    init.add_argument("--whisperx-package", type=Path, required=True)
    init.add_argument("--model", required=True); init.add_argument("--batch-size", type=int, default=20); init.add_argument("--batch-sizes", help="Optional comma-separated partition, each 1-20")
    for name in ("prepare", "wait-request", "finalize"):
        cmd = commands.add_parser(name); cmd.add_argument("--journal", type=Path, required=True); cmd.add_argument("--batch-number", type=int, required=True)
    confirm = commands.add_parser("confirm-not-submitted"); confirm.add_argument("--journal", type=Path, required=True); confirm.add_argument("--batch-number", type=int, required=True); confirm.add_argument("--reason", required=True)
    for name in ("record-submit", "record-wait", "record-assets"):
        cmd = commands.add_parser(name); cmd.add_argument("--journal", type=Path, required=True); cmd.add_argument("--batch-number", type=int, required=True); cmd.add_argument("--response", type=Path, required=True)
        if name == "record-submit": cmd.add_argument("--evidence-source", choices=["flow_generate_response", "flow_status_reconciliation"], default="flow_generate_response")
    download = commands.add_parser("prepare-download"); download.add_argument("--journal", type=Path, required=True); download.add_argument("--batch-number", type=int, required=True)
    record_download = commands.add_parser("record-download"); record_download.add_argument("--journal", type=Path, required=True); record_download.add_argument("--batch-number", type=int, required=True); record_download.add_argument("--scene-id", required=True); record_download.add_argument("--response", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "init":
        state = initialize_bridge(args.input, args.metadata, args.journal, episode_id=args.episode_id,
                                  output_dir=args.output_dir, inventory_dir=args.inventory_dir,
                                  model=args.model, batch_size=args.batch_size,
                                  batch_sizes=[int(v) for v in args.batch_sizes.split(",")] if args.batch_sizes else None,
                                  episode_root=args.episode_root, whisperx_package=args.whisperx_package)
        output = {"episode_id": state["episode_id"], "scene_count": len(state["scenes"]),
                  "batch_count": state["batch_count"], "journal": str(args.journal)}
    elif args.command == "prepare": output = prepare_mcp_batch(args.journal, args.batch_number)
    elif args.command == "confirm-not-submitted": output = confirm_not_submitted(args.journal, args.batch_number, args.reason)
    elif args.command == "record-submit": output = record_mcp_submission(args.journal, args.batch_number, _response_json(args.response), args.evidence_source)
    elif args.command == "wait-request": output = wait_request(args.journal, args.batch_number)
    elif args.command == "record-wait": output = record_mcp_wait(args.journal, args.batch_number, _response_json(args.response))
    elif args.command == "record-assets": output = record_mcp_assets(args.journal, args.batch_number, _response_json(args.response))
    elif args.command == "prepare-download": output = prepare_mcp_downloads(args.journal, args.batch_number)
    elif args.command == "record-download": output = record_mcp_download(args.journal, args.batch_number, args.scene_id, _response_json(args.response))
    else: output = finalize_mcp_batch(args.journal, args.batch_number)
    print(json.dumps(output, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
