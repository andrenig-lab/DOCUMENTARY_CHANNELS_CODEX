# Vox B→C Exporter v1.1.0

**Status:** implementation candidate with synthetic regression coverage.  
**Scope:** approved Global Dossiers/Visual Planning v2 source → Vox B→C v1.1.0 candidate ZIP.  
**Not in scope:** editorial approval creation, audio editing, image approval creation, animation, rendering, muxing or final audiovisual QC.

## 1. v1.1 changes

Exporter v1.1 resolves channel provenance and enforces the Phase B visual taxonomy.

- Requires `handoff/a_to_b_handoff.json`.
- Validates the A→B envelope through Core `validate_handoff()`.
- Requires `from_phase=A`, `to_phase=B`, `editorial_package_status=APPROVED_FOR_PHASE_B`, non-empty `channel_id` and `handoff_id`, and an exact match between handoff `episode_id` and export-config `episode_id`.
- Copies `channel_id` and `source_handoff_id` into the additive delivery manifest fields.
- Preserves the original A→B handoff envelope in the output ZIP and records its hash in `handoff_audit.json`.
- Requires canonical `visual_function` and `visual_method` values from `PHASE_B/VISUAL_PLANNING_V2/VISUAL_TAXONOMY_v1.0.0.md`.
- Validates optional `motion_type` against the documented 15-value Phase B motion vocabulary.

Channel identity is never inferred from project ID, visual model, folder name or appearance. The source handoff is the authority. The Vox exporter does not hardcode a channel ID.

## 2. Source folder contract

```text
SOURCE_ROOT/
  handoff/
    a_to_b_handoff.json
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
    animation_plan.csv              (optional)
    visual_specs/                    (optional)
```

The A→B envelope must satisfy the Core handoff contract and carry the approved episode/channel identity. It is not a replacement for the B→C package manifest; it is retained as provenance.

The scene plan must include `visual_function` and `visual_method` using the canonical values. The scene plan, source files and asset manifest are otherwise governed by the v1.0.0 exporter contract and Phase B workflow.

## 3. Canonical values

Visual functions:
`ESTABLISH`, `IDENTIFY`, `EVIDENCE`, `EXPLAIN`, `COMPARE`, `SEQUENCE`, `LOCATE`, `CONTEXTUALIZE`, `TRANSITION`, `EMPHASIZE`, `HOLD`, `RECAP`.

Visual methods:
`ARCHIVE`, `PHOTOGRAPH`, `DOCUMENT`, `MAP`, `CHART`, `PROGRAMMATIC_VISUALIZATION`, `EDITORIAL_COMPOSITION`, `ILLUSTRATION`, `RECONSTRUCTION`.

Requested motion:
`HOLD`, `PUSH_IN`, `PULL_OUT`, `PAN`, `TILT`, `TRACK`, `PARALLAX`, `LAYER_REVEAL`, `MAP_TRAVEL`, `DOCUMENT_REVEAL`, `COUNTER_BUILD`, `LINE_DRAW`, `OBJECT_MOVE`, `CUT`, `MATCH_CUT`.

Unknown values block export. No fallback classification is invented.

## 4. Operating rule and gates

The exporter remains fail-closed. It only packages records whose upstream gates and approvals explicitly exist. It never creates approvals, invents narration, estimates final timing, alters audio, or upgrades pending assets.

The existing config still supplies project/episode/model identity, four explicit approval gates and chapter WAV paths. The episode ID in config must equal the episode ID in the validated A→B envelope. Channel ID is not copied from config.

The exporter measures WAV duration, checks narration against explicitly referenced transcript segments, verifies asset and audio hashes, validates approvals/rights/provenance, resolves N:N asset links and validates the generated package with the repository B→C validator.

## 5. Output changes

In addition to the v1.0.0 output, the ZIP includes:
- `handoff/a_to_b_handoff.json` — original approved A→B envelope;
- `delivery_manifest.json.channel_id` — copied from the A→B envelope;
- `delivery_manifest.json.source_handoff_id` — copied from the A→B envelope;
- `handoff_audit.json` entries for channel ID, source handoff ID and the A→B envelope SHA-256.

These are additive provenance fields. The exporter does not change the active B→C contract's scene timing, audio, approval or asset semantics.

## 6. Commands

Read-only audit:

```powershell
python -m documentary_core.adapters.vox_bc_export --source "D:\PATH\TO\PHASE_B_SOURCE" --config "D:\PATH\TO\export_config.json" --dry-run
```

Create only after a genuinely approved source passes the dry-run:

```powershell
python -m documentary_core.adapters.vox_bc_export --source "D:\PATH\TO\PHASE_B_SOURCE" --config "D:\PATH\TO\export_config.json" --output "D:\PATH\TO\episode_vox_bc.zip"
```

## 7. Status and limits

A passing exporter result is not target-Windows homologation or rendering approval. Exporter v1.1.0 still accepts WAV only and does not execute animation, render, mux or final audiovisual QC. Synthetic fixtures remain explicitly synthetic and never represent real episode approval.
