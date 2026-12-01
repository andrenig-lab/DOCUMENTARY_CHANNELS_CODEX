# Vox B→C Exporter v1.0.0

**Status:** superseded by `VOX_BC_EXPORTER_v1.1.0.md`; retained for historical reference.  
**Scope:** convert an explicitly approved Global Dossiers/Vox Visual Planning v2.0.0 source folder into the normalized Vox B→C v1.1.0 candidate ZIP.  
**Not in scope:** editorial approval, audio recording/editing, visual approval, animation, rendering, muxing or final audiovisual QC.

## 1. Operating rule

The exporter is fail-closed. It only packages source material whose upstream gates and records already say it is approved. It never creates an approval, invents narration, estimates final timing, alters audio, or upgrades a pending asset.

The current version accepts chapter audio as readable WAV files and measures duration using Python's WAV reader. MP3 and other formats are explicitly rejected until a separately tested measurement path is implemented.

## 2. Source folder contract

The input directory must contain:

```text
SOURCE_ROOT/
  assets/
    ... source image bytes ...
  narration/
    ... final chapter WAVs ...
  planning/
    scene_plan_v2.csv
    asset_manifest.csv
    transcript_timestamps.csv
    approval_log.csv
    image_approvals.csv
    source_register.csv
```

The source CSVs are based on the templates in `PHASE_B/VISUAL_PLANNING_V2/`. All paths in `asset_manifest.csv` and the config's chapter `audio_path` are relative to `SOURCE_ROOT`.

### Required fields

- Scene plan: all Visual Planning v2 required fields, including `timestamp_basis`, chapter-local start/end, exact narration, `narration_segment_ids`, model lock, `image_approval_status` and `asset_ids`.
- Asset manifest: `asset_id`, primary `scene_id`, `asset_type`, `relative_path`, `approval_status`, `sha256`, `license_status`, `source_id` (must resolve in source_register) and `provenance`. Optional `scene_ids` may preserve additional source relations.
- Transcript: `chapter_id`, `segment_id`, `start_time`, `end_time`, `text_exact`.
- Image approvals: `asset_id`, `generated_file`, `review_status`, `approved_by`, `approval_date`, `approved_sha256`.
- Approval log: `approval_id`, `episode_id`, `scene_id`, `asset_id`, `stage`, `version`, `status`, `reviewer`, `approved_at_utc`.
- Source register: `source_id`, `source_type`, `source_reference`, `license_status`, `verification_status`.

The asset manifest's primary scene is retained. Additional scene relationships are derived only from the explicit `asset_ids` listed in each scene row and emitted to `planning/asset_scene_links.csv`.

## 3. Export configuration

The config is a separate JSON file and is validated against `SCHEMAS/core/v1.0.0/vox-bc-export-config.schema.json`.

Example structure (illustrative values only):

```json
{
  "project_id": "GLOBAL_DOSSIERS",
  "episode_id": "GD-YYYY-MM-DD-EPISODE",
  "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
  "visual_module_ids": ["FLAT_VECTOR_2D"],
  "editorial_gate": {
    "status": "APPROVED",
    "approved_by": "EDITORIAL_OWNER",
    "approved_at_utc": "2026-12-01T12:00:00Z"
  },
  "audio_gate": {
    "status": "LOCKED",
    "approved_by": "AUDIO_OWNER",
    "approved_at_utc": "2026-12-01T12:00:00Z"
  },
  "visual_plan_gate": {
    "status": "APPROVED",
    "approved_by": "VISUAL_OWNER",
    "approved_at_utc": "2026-12-01T12:00:00Z"
  },
  "handoff_gate": {
    "status": "APPROVED",
    "approved_by": "HANDOFF_OWNER",
    "approved_at_utc": "2026-12-01T12:00:00Z"
  },
  "chapters": [
    {
      "chapter_id": "CH001",
      "audio_path": "narration/chapter_001.wav"
    }
  ]
}
```

This example is a schema illustration, not an approval for any real episode. Gate records must come from the responsible upstream owners. Do not copy the example identities or timestamps into a production config.

## 4. Checks performed

1. All four upstream gates are explicit, correctly statused and carry reviewer plus UTC timestamp.
2. Episode/project/model identity is present and the visual model is one of the five canonical Global Dossiers models.
3. Each chapter WAV exists, is readable, has positive measured duration, and is hashed. Chapter offsets are calculated from measured durations.
4. Scene rows pass the Visual Planning v2 adapter, use `CHAPTER_LOCAL_SECONDS`, stay within measured chapter duration, and preserve the episode-locked model.
5. Every scene's exact narration text matches the transcript segments explicitly listed by `narration_segment_ids` (whitespace-only normalization).
6. Every asset exists, is hashed, has an approved manifest status, has a non-unresolved rights status, and is referenced by at least one scene.
7. Each image approval is explicitly APPROVED, identifies the exact source file, and its `approved_sha256` matches the delivered bytes.
8. Each asset has a matching approved approval-log record for the configured episode.
9. Source register has provenance and non-unresolved rights/verification states.
10. Generated output is validated by the repository Vox B→C validator before ZIP creation.

No image approval is inferred from a file hash. A hash proves byte identity only; approval must be an explicit record bound to that hash.

## 5. Output package

The exporter writes:
- root `delivery_manifest.json`;
- normalized `planning/scene_plan.csv`;
- preserved `planning/scene_plan_v2.csv`;
- normalized `planning/asset_manifest.csv`;
- explicit `planning/asset_scene_links.csv`;
- `planning/transcript_timestamps.csv`;
- `planning/approval_log.csv` and `planning/source_register.csv`;
- preserved source scene plan and asset manifest under `vox_source/plans/`;
- preserved image approvals under `vox_source/approvals/`, source register under `vox_source/research/`, and source transcript under `vox_source/inputs/`;
- the complete Phase B `planning/` source tree under `vox_source/phase_b_planning/`, including continuity/QC registers and future source files;
- optional animation plan and structured visual specs at the additional FASE C runtime paths under `vox_source/plans/`;
- chapter WAVs under `narration/`;
- assets under deterministic `assets/{asset_id}.{extension}` paths;
- `handoff_audit.json` with source, audio and asset hashes plus limitations.

Original source audio and asset bytes are copied without transformation. The source folder is not modified. Existing output ZIPs are never overwritten. ZIP entries use stable ordering and fixed timestamps. Only known text formats are deflated; media and unknown/binary files are stored verbatim to avoid exceeding the FASE C Importer's compression-ratio security limit. JSON sidecars use explicit LF newlines, making identical source bytes produce byte-identical ZIPs on Windows and POSIX.

## 6. Commands

Read-only audit:

```powershell
python -m documentary_core.adapters.vox_bc_export --source "D:\\PATH\\TO\\PHASE_B_SOURCE" --config "D:\\PATH\\TO\\export_config.json" --dry-run
```

Create the ZIP after all gates and records are genuinely approved:

```powershell
python -m documentary_core.adapters.vox_bc_export --source "D:\\PATH\\TO\\PHASE_B_SOURCE" --config "D:\\PATH\\TO\\export_config.json" --output "D:\\PATH\\TO\\episode_vox_bc.zip"
```

A dry run creates no files. A blocked audit returns a list of errors. The export command creates no ZIP if validation fails.

## 7. Status semantics

- `BLOCKED`: one or more requirements are missing, invalid, unresolved or inconsistent.
- `READY_TO_PACKAGE`: a production source passes the read-only audit; no ZIP has yet been created.
- `READY_FOR_BC_IMPORT`: a non-synthetic ZIP was created and passed the repository Vox B→C validator.
- `SYNTHETIC_TEST_READY` / `SYNTHETIC_TEST_PACKAGE_VALIDATED`: test fixture only. The package is marked `SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE` and must never be presented as a real production handoff.

Passing the repository validator is not equivalent to target-Windows homologation or successful rendering. The real FASE C importer, preflight, timeline, engine, render, mux and QC remain separate gates.

## 8. Known limitations

- WAV chapter audio only; other audio formats are blocked.
- The exporter checks narration text against referenced transcript segments, but it cannot prove the transcript was correctly aligned to the actual spoken waveform. That remains an editorial/audio verification gate.
- The exporter preserves optional structured visual-spec JSON and animation-plan source files at the FASE C runtime paths, but does not execute descriptive motion prose or convert it into keyframes, camera paths or engine commands.
- No renderer is invoked and no final video is produced.
- A real episode remains untested until its Phase A approval, final chapter WAVs, final timestamps and content-bound image approvals exist.

## 9. Synthetic test policy

All exporter fixtures use synthetic test-only narration, WAV audio, asset bytes, provenance and approval markers. Their output is explicitly labelled synthetic. They validate file mapping, gate enforcement, hashes, transcript matching, chapter duration measurement, shared-asset linking, deterministic packaging and repository importer compatibility only.

They do not establish that a real Global Dossiers episode is ready or approved.
