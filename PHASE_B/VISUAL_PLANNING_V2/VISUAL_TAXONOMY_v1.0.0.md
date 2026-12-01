# Visual Planning v2 — Controlled Visual Taxonomy v1.0.0

**Status:** canonical normalization layer for Visual Planning v2.  
**Scope:** Global Dossiers/Vox scene plans. The shared visual-function vocabulary may be used by Fern, but Fern must retain its own approved visual direction and asset/method choices.  
**Source basis:** `VISUAL_PLANNING_WORKFLOW.md`, `SCENE_PLAN_DATA_DICTIONARY_v2.md`, `FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md`.

## 1. Visual function

The Phase B workflow explicitly enumerates these twelve values. The CSV value is case-sensitive and must use the uppercase token:

| Canonical token | Meaning |
|---|---|
| `ESTABLISH` | Establish a place, period, situation or system |
| `IDENTIFY` | Identify a person, object, entity or component |
| `EVIDENCE` | Present direct or traceable evidence |
| `EXPLAIN` | Explain a mechanism, relationship or process |
| `COMPARE` | Compare entities, values, states or alternatives |
| `SEQUENCE` | Show ordered events or stages |
| `LOCATE` | Establish geographic/spatial location |
| `CONTEXTUALIZE` | Supply necessary context |
| `TRANSITION` | Connect narrative ideas/chapters |
| `EMPHASIZE` | Draw attention to a specific fact or consequence |
| `HOLD` | Deliberately sustain a visual state |
| `RECAP` | Summarize or consolidate previously established information |

A secondary function may be recorded in an extension field, but the primary `visual_function` field contains exactly one token.

## 2. Visual method

The Phase B data dictionary and workflow enumerate nine resource/method categories. This file assigns stable machine tokens to those exact categories:

| Canonical token | Source category | Interpretation |
|---|---|---|
| `ARCHIVE` | archive / authentic archive | Authentic archival material; provenance remains mandatory |
| `PHOTOGRAPH` | photo / photograph | Photographic material; provenance/authenticity must be recorded |
| `DOCUMENT` | document | Document or document image |
| `MAP` | map | Cartographic material |
| `CHART` | chart | Chart/data graphic |
| `PROGRAMMATIC_VISUALIZATION` | programmatic / programmatic visualization | Graphic or visualization created programmatically |
| `EDITORIAL_COMPOSITION` | composition / editorial composition | Designed editorial composition using identified elements |
| `ILLUSTRATION` | illustration | Illustrative representation, not direct documentary evidence |
| `RECONSTRUCTION` | reconstruction | Explicitly identified reconstruction; never presented as authentic archive |

The canonical token is the value stored in `visual_method`. Original prose or provider detail belongs in `visual_method_notes` or the source sidecar. Unknown values block export; they are not guessed or silently mapped.

## 3. Motion

The Phase B motion vocabulary remains the exact list in `CAMERA_MOTION_AND_RHYTHM_RULES.md`:
`HOLD`, `PUSH_IN`, `PULL_OUT`, `PAN`, `TILT`, `TRACK`, `PARALLAX`, `LAYER_REVEAL`, `MAP_TRAVEL`, `DOCUMENT_REVEAL`, `COUNTER_BUILD`, `LINE_DRAW`, `OBJECT_MOVE`, `CUT`, `MATCH_CUT`.

It represents requested visual intent, not an execution mode. The FASE C resolved mode remains a separate field. `NONE` is a legacy absence sentinel, not an additional movement value.

## 4. Channel identity and provenance

The authoritative channel identity is inherited from the approved A→B handoff envelope (`from_phase=A`, `to_phase=B`, `editorial_package_status=APPROVED_FOR_PHASE_B`). The handoff envelope's `episode_id` must match the export episode. The `channel_id` is copied unchanged from that envelope into the delivery manifest and each scene-composition record.

Do not derive channel identity from `project_id`, `visual_model_id`, a folder name, or visual appearance. Do not hardcode an assumed channel ID. Missing, invalid or mismatched A→B handoff metadata blocks export.

The required source path in a Phase B export package is `handoff/a_to_b_handoff.json`. This is a source artifact, not a replacement for the active Vox B→C v1.1.0 contract; the exporter carries it forward as provenance metadata.

## 5. Compatibility

The canonical vocabularies in this document are enforced by:
- `CORE/documentary_core/adapters/visual_planning_v2.py`;
- `CORE/documentary_core/adapters/vox_bc_export.py`;
- `TOOL_CONTRACTS/schemas/scene-composition.v1.2.0.schema.json`;
- `scripts/validate_scene_composition.py`.

A new or unknown value requires a versioned taxonomy update and tests. It must not be silently normalized.
