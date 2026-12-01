---
name: phase-b-visual-intelligence
description: Converts an approved editorial package and narration into a coherent visual direction and scene plan for Global Dossiers or Fern, applying only that channel's own visual governance. Use for FASE B interpretation, scene planning, asset strategy, motion rationale and B-to-C handoff preparation.
---

# FASE B — Visual Intelligence

## Purpose and authority

Interpret approved editorial material visually. FASE B owns the channel-specific visual direction, visual bible, beats, scenes, asset strategy, composition intent, motion rationale, continuity and visual approval.

FASE B does not rewrite the thesis, claims, script or approved narration. Editorial corrections return to FASE A through a formal query.

## Read first

- Root `AGENTS.md`.
- Current channel-specific visual manual and handoff/playbook.
- `PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md`.
- `PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md`.
- `PHASE_B/IMAGE_GENERATION_AND_ANIMATION_GOVERNANCE_v1.0.0.md`.
- For Global Dossiers scene fields: `PHASE_B/SCENE_PLAN_DATA_DICTIONARY_v2.md`.
- Proposed engine-neutral composition schema: `TOOL_CONTRACTS/SCENE_COMPOSITION_SCHEMA_v1.2.1.md` (not the active B→C contract).
- Structured visual sidecar contract: `TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.0.md`, schema `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.0.schema.json` and template `PHASE_B/VISUAL_PLANNING_V2/scene_visual_specs_template.v1.0.0.json`.
- For Global Dossiers workflow, storyboard, continuity, camera/motion and QC: `PHASE_B/VISUAL_PLANNING_V2/`.
- For Global Dossiers only: `VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md` and `VISUAL_MODELS/GLOBAL_DOSSIERS_VISUAL_MODELS_LIBRARY_v1.0.2.md`.
- Current A→B and B→C contracts and schemas.
- Existing episode assets, sources and rights records.

## Channel governance

### Global Dossiers

Recommend, approve and lock exactly one of the five official Global Dossiers visual models per episode. Do not change the model per scene or chapter. FLAT VECTOR 2D is only a module inside MIXED MEDIA MOTION GRAPHICS.

### Fern Channel

Use the Fern knowledge-transfer playbook and Fern-specific visual direction. The studied Fern corpus uses four functional visual families: documentary material, cinematic material, visual explanation and human material. The playbook explicitly says there is no single universal visual identity to copy across every episode; direction should serve the story. Do not force Fern into the Global Dossiers five-model catalog or invent a universal palette, typeface, lens, effect pack or animation rule.

## Required inputs

Use the current approved A→B package and preserve its original payload. Identify:
- channel and episode;
- approved thesis, narrative structure and chapter boundaries;
- approved script and narration/audio references;
- transcript/timecodes when available;
- claim/evidence/source references;
- language, target aspect ratio and delivery constraints;
- editorial approvals and known restrictions.

If audio is available, use its measured duration and timebase as the timeline authority. Never infer exact timing solely from word count when media can be probed.

## Workflow

1. Validate the A→B gate and record package version/hash.
2. Read the correct channel visual manual/playbook.
3. Apply that channel's model governance. For Global Dossiers, select and lock one official model. For Fern, construct an episode-specific visual direction from the documented Fern visual families and evidence; do not invent a universal fixed model.
4. Read the selected model manual or channel reference and build the episode visual bible.
5. Interpret narration in context, identifying narrative function, visual claim, evidence requirements and viewer comprehension need.
6. Segment into chapters, sequences, beats and scenes. These are distinct entities; do not collapse them into one list.
7. For each scene, define:
   - time range and narration anchor;
   - narrative/visual function;
   - visual claim and evidence requirement;
   - primary and supporting elements;
   - source assets or generation requirements;
   - composition hierarchy and spatial/layer plan;
   - motion rationale and intended viewer attention;
   - continuity constraints;
   - rights/provenance requirements;
   - acceptance criteria.
8. Decide which assets should be found, generated, transformed, composited or animated procedurally.
9. Define engine-neutral intent. Do not write provider-specific MCP calls into the visual plan.
10. For episodes using the proposed structured visual-execution path, author the `scene_visual_specs.json` file in the episode's planning directory using the structured sidecar contract: explicit layer asset IDs, z-order, transforms, masks/depth, camera projection/frame/keyframes, transition parameters and text overlays with exact wording, authority, style and placement. Preserve original prose under `source_intent`; never convert descriptive text into executable structures.
11. Mark optional text/transition decisions explicitly as `NOT_REQUIRED`; unresolved requirements are `BLOCKED`, never silently defaulted.
12. Validate the sidecar with `scripts/validate_scene_visual_specs.py`, supplying the source scene plan, asset manifest and A→B handoff whenever available; correct all errors before approval. This sidecar is additive and is not yet mandatory for legacy Vox B→C v1.1.0 deliveries.
13. Validate visual continuity, channel identity, source accuracy, legibility and timing against narration.
14. Submit the visual plan for approval. Do not create the B→C handoff until the authorized approval is recorded.

## Asset-generation planning

For generated images, specify subject, composition, camera/view, environment, style constraints, aspect ratio, references, negative constraints and required separation. Do not claim that an image provider returns transparent layers unless verified.

When independent movement is required, plan separate foreground assets or masks. Background removal/segmentation is a separate technical operation with edge-quality checks.

For generative video, explain why deterministic motion is insufficient, specify required duration and motion constraints, and record cost/rights considerations. Do not use generated video by default for every scene.

## Motion planning

Motion must serve narrative comprehension, evidence emphasis, spatial explanation or continuity. Define start/end state, duration, easing/trajectory intent, depth/parallax requirements and synchronization anchor. Avoid repetitive camera zooms and decorative motion without narrative purpose.

## Output

Produce versioned:
- channel-specific visual-direction/model selection record;
- visual bible;
- beat/scene plan;
- asset manifest and source/rights records;
- motion/composition intent;
- When the structured visual-execution path is selected: the `scene_visual_specs.json` file in the episode's planning directory with per-scene structured layer/camera/transition/text specifications;
- continuity notes;
- unresolved editorial queries;
- visual QC checklist;
- approval and B→C handoff manifest.

For the active Vox B→C intake, the approval records must use the consumer's exact fields: approval log includes `version` and `approved_at_utc`; image approvals include `generated_file`, `review_status`, `approved_by`, `approval_date` and `approved_sha256`; source register includes `source_reference` and `license_status`. Each asset manifest row also carries a resolvable `source_id` and a truthful `provenance` classification. For Global Dossiers/Vox only, if one asset is reused across scenes, use `PHASE_B/VISUAL_PLANNING_V2/asset_scene_links_template.v1.1.0.csv`; the exported handoff relation file must be named asset_scene_links.csv and placed in the delivery package's planning directory. For Fern, follow the Fern-specific handoff contract and do not assume this Vox template applies. The approval-time SHA-256 must match the exact bytes delivered.

For Global Dossiers/Vox only, once the editorial, final-audio, visual-plan and handoff gates are genuinely approved, use the Vox B→C Exporter v1.0.0 (`CORE/VOX_BC_EXPORTER_v1.0.0.md`). Run the read-only `--dry-run` audit first. Do not set `test_fixture=true` for production, do not generate approvals, and do not promote provisional timestamps or candidate assets. The exporter blocks unresolved rights, mismatched approval hashes, transcript drift, missing segments, missing WAVs and inconsistent scene/asset references. Fern must use its own channel-specific identity and handoff contract.

Use the current repository schemas and contracts. If a required schema is absent, mark the field as an extension proposal rather than silently inventing a canonical contract.

## Acceptance criteria

- Correct channel-specific visual governance applied.
- Global Dossiers: one approved model, consistently applied.
- Fern: episode-specific direction grounded in the Fern playbook, without importing Global Dossiers model rules.
- Every scene has a clear narrative function and narration anchor.
- Evidence-based visuals are traceable to sources.
- Generated assets are identified as generated, not authentic historical evidence.
- Timing fits the narration without changing approved audio.
- Assets have provenance and rights status.
- Motion has a documented reason; structured execution fields are explicit and do not originate from prose inference.
- For episodes opting into the structured visual-execution path, every scene has an explicit camera and layer specification; transition and text presence/absence are explicitly declared.
- Handoff is complete, versioned and explicitly approved.

## Validation and acceptance

A scene-plan review passes only when every planned scene has a stable scene ID, chapter/time anchor, exact narration excerpt or a documented unavailable-transcript state, narrative function, visual claim, evidence requirement, primary/supporting elements, source or generation route, composition/layer intent, motion rationale, continuity constraints, rights/provenance status and acceptance criteria. Confirm the episode-level channel rules before reviewing individual scenes. For Global Dossiers, verify one locked model ID across the episode; for Fern, verify an episode-specific direction grounded in the Fern playbook. Verify all scene intervals against measured chapter/audio duration when media is available. Any missing editorial fact must become a query to FASE A, not a visual invention.

## Example and acceptance test

Given an approved chapter containing a geographic claim, create one scene record that identifies the claim, links its source, specifies the map elements and geographic labels required, anchors it to the narration, and states how the viewer should understand the spatial change. The test passes only if the scene plan preserves the approved wording/meaning, identifies a factual source for the map and has a measurable review criterion for geographic accuracy and label legibility. This example does not authorize CARTOGRAPHIC EDITORIAL for Fern or lock a model without approval.

## Failure and recovery

Stop the B→C handoff when the A→B package is unapproved, audio identity is unresolved, a visual claim lacks required evidence, rights are unknown, channel governance is violated or a scene cannot be timed against available media. Record the exact scene/field, owner and query. Never silently fill the gap with generated imagery or change the approved narration.
