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
        for row in state["scenes"]:
            if row["scene_id"] not in known or row["prompt"] != known[row["scene_id"]].prompt or row["asset_id"] != known[row["scene_id"]].asset_id:
                raise ValueError("Journal scene identity/prompt differs from source plan")
        return state
    state = {"schema_version": "1.0.0", "episode_id": episode_id, "created_at": datetime.now(timezone.utc).isoformat(),
             "scenes": [{**asdict(s), "batch_id": None, "job_id": None, "request_state": "PENDING",
                         "download_state": "PENDING", "file_path": None, "sha256": None,
                         "provider_model": None, "provider_prompt": None,
                         "provider_created_at": None, "credits_reported": None} for s in scenes]}
    _atomic_json(path, state)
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
                 register_asset: Callable[[Scene, Path, dict[str, Any]], Any] | None = None):
        self.journal_path, self.output_dir = journal_path, output_dir
        self.submit, self.wait, self.download, self.model = submit, wait, download, model
        self.register_asset = register_asset

    def run(self, episode_id: str, scenes: list[Scene], batch_size: int = 20, provider_limit: int = 100) -> dict[str, Any]:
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
    if isinstance(value, dict): return value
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
    parser.add_argument("input", type=Path, help="UTF-8 file containing the canonical INSERT ALL SCENES block")
    parser.add_argument("--episode-id", required=True)
    parser.add_argument("--metadata", type=Path, required=True, help="JSON object keyed by scene_id with asset_id and asset_role")
    parser.add_argument("--batch-size", type=int, default=20)
    args = parser.parse_args()
    scenes = parse_insert_all_scenes(args.input.read_text(encoding="utf-8"), args.episode_id, json.loads(args.metadata.read_text(encoding="utf-8")))
    batches = make_batches(scenes, args.batch_size)
    print(json.dumps({"episode_id": args.episode_id, "scene_count": len(scenes), "batch_count": len(batches),
                      "batches": [[s.scene_id for s in batch] for batch in batches]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
