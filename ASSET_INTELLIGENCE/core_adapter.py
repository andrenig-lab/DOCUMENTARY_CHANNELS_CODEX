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
