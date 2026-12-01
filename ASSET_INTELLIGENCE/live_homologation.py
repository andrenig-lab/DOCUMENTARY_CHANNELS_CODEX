"""One-shot live Stage 4 acceptance: providers -> download -> inspect -> inventory -> Core."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from asset_intelligence import (
    append_inventory,
    download,
    inspect_media,
    search_internet_archive,
    search_loc,
    search_wikimedia,
)
from core_adapter import register_candidate
from documentary_core.service import CoreService
from documentary_core.workspace import EpisodeWorkspace


def main() -> int:
    query = "Apollo 11 1969"
    report: dict = {"query": query, "providers": {}, "approval_status": "PENDING_REVIEW"}

    # Verify each public provider independently; a failure is reported, never hidden.
    provider_calls = {
        "wikimedia_commons": lambda: search_wikimedia(query, 5),
        "library_of_congress_photos": lambda: search_loc(query, "photos", 5),
        "internet_archive_movies": lambda: search_internet_archive(query, "movies", 5),
    }
    results = {}
    errors = {}
    for name, call in provider_calls.items():
        try:
            results[name] = call()
            report["providers"][name] = {"status": "OK", "candidate_count": len(results[name])}
        except Exception as exc:  # preserve provider-level diagnostics
            errors[name] = f"{type(exc).__name__}: {exc}"
            report["providers"][name] = {"status": "ERROR", "error": errors[name]}

    if errors:
        report["status"] = "FAILED_PROVIDER_CHECK"
        print(json.dumps(report, indent=2))
        return 1

    # Prefer a Wikimedia still with a direct file URL, then a LOC photograph.
    candidates = [
        c for c in results["wikimedia_commons"]
        if c.media_type == "image" and c.download_url and c.license_name
    ]
    candidates += [
        c for c in results["library_of_congress_photos"]
        if c.media_type == "image" and c.download_url
    ]
    if not candidates:
        report["status"] = "NO_DOWNLOADABLE_IMAGE_CANDIDATE"
        print(json.dumps(report, indent=2))
        return 1

    candidate = candidates[0]
    with tempfile.TemporaryDirectory(prefix="documentary-stage4-") as temp:
        root = Path(temp)
        workspace = EpisodeWorkspace(root / "workspace", "GLOBAL_DOSSIERS", "STAGE4_LIVE_HOMOLOGATION")
        episode_path = workspace.initialize()
        target_dir = episode_path / "assets" / "candidates"

        try:
            download_record = download(candidate.download_url, target_dir, max_bytes=20 * 1024 * 1024)
            inspection = inspect_media(download_record["path"])
            inventory_path = append_inventory(episode_path / "assets", candidate, download_record, inspection)

            core = CoreService(root / "core")
            registered = register_candidate(
                core,
                "STAGE4_LIVE_HOMOLOGATION",
                {
                    **candidate.__dict__,
                    "download_url": candidate.download_url,
                },
                episode_path,
                download_record,
            )
            source_record = core.get_entity("sources", registered["source_id"])
            asset_record = core.get_entity("assets", registered["asset_id"])

            if asset_record["sha256"] != inspection["sha256"]:
                raise RuntimeError("Core asset SHA-256 does not match inspected file")
            if asset_record["approval_status"] != "PENDING_REVIEW":
                raise RuntimeError("Asset was unexpectedly approved")
            if source_record["url"] != candidate.source_url:
                raise RuntimeError("Core source URL does not match selected candidate")

            report.update({
                "status": "LIVE_TECHNICAL_HOMOLOGATION_PASSED",
                "selected_candidate": {
                    "provider": candidate.provider,
                    "title": candidate.title,
                    "source_url": candidate.source_url,
                    "download_url": candidate.download_url,
                    "license_name": candidate.license_name,
                    "license_url": candidate.license_url,
                },
                "download": {
                    "size_bytes": download_record["size_bytes"],
                    "content_type": download_record["content_type"],
                    "sha256": download_record["sha256"],
                },
                "inspection": {
                    key: inspection.get(key)
                    for key in ("media_type", "format", "width", "height", "mode", "sha256")
                    if key in inspection
                },
                "inventory_written": inventory_path.is_file(),
                "core_registration": registered,
                "core_sha256_match": True,
                "rights_and_approval": "PENDING_REVIEW",
                "semantic_visual_review": "NOT_PERFORMED_BY_AUTOMATED_CI",
            })
        except Exception as exc:
            report["status"] = "FAILED_INTEGRATED_FLOW"
            report["error"] = f"{type(exc).__name__}: {exc}"
            print(json.dumps(report, indent=2))
            return 1

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
