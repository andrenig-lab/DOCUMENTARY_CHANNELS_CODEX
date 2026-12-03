"""Bridge Asset Intelligence candidates into the existing Core records."""
from __future__ import annotations
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

def register_candidate(core_service: Any, episode_id: str, candidate: dict,
                       workspace_root: str | Path, download_record: dict | None = None,
                       actor: str = "asset-intelligence") -> dict[str, str]:
    from documentary_core.models import Asset, Source
    provider = candidate["provider"]
    source_id = "SRC_" + hashlib.sha256(
        f"{provider}:{candidate['source_id']}".encode("utf-8")
    ).hexdigest()[:16]
    relative_path = digest = None
    if download_record:
        path = Path(download_record["path"]).resolve()
        root = Path(workspace_root).resolve()
        try:
            relative_path = path.relative_to(root).as_posix()
        except ValueError as exc:
            raise ValueError("Asset must be stored inside the episode workspace") from exc
        digest = download_record["sha256"]
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(chunk)
        if h.hexdigest() != digest:
            raise ValueError("Asset hash changed before registration")
    source = Source(
        source_id=source_id, source_kind=provider, title=candidate["title"],
        url=candidate["source_url"], creator=candidate.get("creator"),
        license_id=candidate.get("license_url"), commercial_use=None,
        attribution_required=True if candidate.get("attribution") else None,
        accessed_at=datetime.now(timezone.utc).isoformat(),
        notes=candidate.get("description") or "",
        metadata={"license_name": candidate.get("license_name"),
                  "rights_status": candidate.get("rights_status", "UNKNOWN"),
                  "attribution": candidate.get("attribution"),
                  "query": candidate.get("query"),
                  "provider_metadata": candidate.get("metadata", {})},
    )
    media_type = candidate.get("media_type", "image")
    asset_type = {"video": "VIDEO", "map": "MAP", "document": "DOCUMENT"}.get(media_type, "PHOTO")
    asset_id = "AST_" + hashlib.sha256(
        f"{episode_id}:{provider}:{candidate['source_id']}".encode("utf-8")
    ).hexdigest()[:16]
    asset = Asset(
        asset_id=asset_id, episode_id=episode_id,
        asset_type=asset_type,
        relative_path=relative_path, sha256=digest, source_ids=[source_id],
        rights_status=candidate.get("rights_status", "UNKNOWN"),
        approval_status="PENDING_REVIEW",
        metadata={"provider": provider, "provider_source_id": candidate["source_id"],
                  "candidate_id": candidate.get("candidate_id"),
                  "title": candidate.get("title"), "creator": candidate.get("creator"),
                  "description": candidate.get("description"),
                  "source_url": candidate["source_url"],
                  "download_url": candidate.get("download_url"),
                  "license_name": candidate.get("license_name"),
                  "license_url": candidate.get("license_url"),
                  "attribution": candidate.get("attribution"),
                  "query": candidate.get("query"),
                  "provider_metadata": candidate.get("metadata", {})},
    )
    try:
        core_service.get_entity("sources", source_id)
    except FileNotFoundError:
        core_service.register_entity("sources", source_id, source, actor=actor)
    core_service.register_entity("assets", asset.asset_id, asset, actor=actor)
    return {"source_id": source_id, "asset_id": asset.asset_id}


def register_generated_image(core_service: Any, episode_id: str, scene_id: str,
                            asset_id: str, image_path: str | Path,
                            workspace_root: str | Path, generation: dict[str, Any],
                            actor: str = "asset-intelligence") -> dict[str, str]:
    """Register a generated still only against an existing episode and verified copy."""
    if not episode_id or not scene_id or not asset_id:
        raise ValueError("Real episode_id, scene_id and asset_id are required")
    core_service.get_episode(episode_id)
    path, root = Path(image_path).resolve(), Path(workspace_root).resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise ValueError("Generated asset must be inside the episode workspace") from exc
    digest_builder = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest_builder.update(chunk)
    digest = digest_builder.hexdigest()
    if not generation.get("sha256") or digest != generation["sha256"]:
        raise ValueError("Generated image hash does not match the registered file")
    job_id = generation.get("job_id")
    if not job_id or not generation.get("prompt"):
        raise ValueError("Generated provenance requires job_id and prompt")
    candidate = {"provider": "google_flow", "source_id": job_id, "title": asset_id,
        "source_url": "https://flow.google.com/", "media_type": "image",
        "rights_status": "PENDING", "license_name": None, "license_url": None,
        "creator": None, "description": f"AI_GENERATED image for {scene_id}",
        "metadata": {"origin_class": "AI_GENERATED", "scene_id": scene_id, "project_asset_id": asset_id,
                     "generation": dict(generation), "approval_status": "PENDING_REVIEW"}}
    expected_source = "SRC_" + hashlib.sha256(f"google_flow:{job_id}".encode("utf-8")).hexdigest()[:16]
    expected_asset = "AST_" + hashlib.sha256(f"{episode_id}:google_flow:{job_id}".encode("utf-8")).hexdigest()[:16]
    try:
        existing = core_service.get_entity("assets", expected_asset)
    except FileNotFoundError:
        existing = None
    if existing is not None:
        if (existing.get("sha256") == digest and existing.get("episode_id") == episode_id
                and expected_source in existing.get("source_ids", [])
                and existing.get("approval_status") == "PENDING_REVIEW"):
            return {"source_id": expected_source, "asset_id": expected_asset}
        raise FileExistsError("Existing Core asset identity conflicts with this generated image")
    return register_candidate(core_service, episode_id, candidate, root,
        {"path": str(path), "sha256": digest}, actor)
