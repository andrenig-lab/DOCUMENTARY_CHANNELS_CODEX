# Scene Composition Schema v1.2.0

**Status:** proposed, engine-neutral design-time schema. It is not the active B→C delivery contract.  
**Schema:** `schemas/scene-composition.v1.2.0.schema.json`  
**Mapping:** `VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.2.0.csv`

## 1. What v1.2 resolves

Version 1.2 resolves the three previously open contract fields using the actual Phase B and Core source contracts:

1. `visual_function`: exact 12-value vocabulary from `VISUAL_PLANNING_WORKFLOW.md`.
2. `visual_method`: nine source categories from `SCENE_PLAN_DATA_DICTIONARY_v2.md`, assigned stable canonical tokens in `VISUAL_TAXONOMY_v1.0.0.md`.
3. `channel_id`: inherited from the validated A→B handoff envelope, not guessed or inferred.

## 2. Canonical visual vocabulary

The schema enforces these exact values:

- Function: `ESTABLISH`, `IDENTIFY`, `EVIDENCE`, `EXPLAIN`, `COMPARE`, `SEQUENCE`, `LOCATE`, `CONTEXTUALIZE`, `TRANSITION`, `EMPHASIZE`, `HOLD`, `RECAP`.
- Method: `ARCHIVE`, `PHOTOGRAPH`, `DOCUMENT`, `MAP`, `CHART`, `PROGRAMMATIC_VISUALIZATION`, `EDITORIAL_COMPOSITION`, `ILLUSTRATION`, `RECONSTRUCTION`.
- Requested motion: the 15 values in `CAMERA_MOTION_AND_RHYTHM_RULES.md`.

The exact source basis, definitions and migration rule are in `PHASE_B/VISUAL_PLANNING_V2/VISUAL_TAXONOMY_v1.0.0.md`. Unknown values block; no automatic guess or silent normalization is performed.

## 3. Channel identity provenance

The authoritative source is `handoff/a_to_b_handoff.json` in the Phase B source package.

It must:
- pass Core `validate_handoff()`;
- identify `from_phase=A`, `to_phase=B`;
- carry `editorial_package_status=APPROVED_FOR_PHASE_B`;
- contain a non-empty `channel_id` and `handoff_id`;
- have `episode_id` identical to the export episode ID.

The exporter copies `channel_id` and `handoff_id` unchanged into the B→C `delivery_manifest.json`, and preserves the original envelope under `handoff/a_to_b_handoff.json`. Each scene-composition record receives the same `channel_id` and `source_handoff_id`.

Never infer channel identity from `project_id`, `visual_model_id`, folder name or appearance. The channel ID itself is not hardcoded by the Vox exporter; it comes from the approved editorial handoff. This preserves the separation between Global Dossiers and Fern and avoids imposing a guessed channel identifier.

## 4. Intent versus execution remains separate

- `visual_intent.visual_function`, `visual_intent.visual_method`, claim, evidence and other visual fields are Phase B semantics.
- `motion.intent_type` is the Phase B requested movement.
- `motion.mode`, `motion.camera_family` and `motion.element_actions` remain FASE C execution decisions.
- Descriptive camera, layer, transition, on-screen text and animation-plan prose are preserved until explicit structured specifications exist.
- Descriptive animation entries remain `PRESERVED_NOT_EXECUTED`.

## 5. Validator behavior

`scripts/validate_scene_composition.py` validates v1.2.0 and cross-scene invariants:
- schema enums and required fields;
- non-empty channel/handoff provenance;
- scene channel and episode identity matching the episode envelope;
- one channel ID per episode;
- unique scene IDs and sequence values;
- non-overlapping chapter-local intervals;
- Global Dossiers model lock and Flat Vector module restriction when a canonical Global Dossiers model is used;
- safe relative asset paths and unique layer IDs;
- approved base-image hash linkage and five-second generated clip limit for Global Dossiers.

The validator accepts an episode document envelope:

```json
{
  "episode_id": "EPISODE_ID_FROM_A_TO_B_HANDOFF",
  "channel_id": "CHANNEL_ID_FROM_A_TO_B_HANDOFF",
  "source_handoff_id": "HANDOFF_ID_FROM_A_TO_B_HANDOFF",
  "scenes": []
}
```

The values above are placeholders, not actual channel IDs.

Run:

```powershell
python scripts/validate_scene_composition.py path\to\scene_compositions.json
python -m unittest discover -s tests -v
```

## 6. B→C compatibility boundary

This schema remains a proposed design-time scene model. It does not replace the operational Vox B→C v1.1.0 candidate. The exporter adds channel provenance to the delivery manifest as an additive field and preserves the A→B envelope as a source artifact. The importer compatibility tests must continue to pass before any production contract adoption.

The schema does not itself measure audio, compare narration against a waveform, inspect image pixels/alpha, clear rights, resolve an Asset Registry or prove renderer capability.
