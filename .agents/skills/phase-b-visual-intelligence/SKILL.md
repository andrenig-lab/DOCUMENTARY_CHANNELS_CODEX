---
name: phase-b-visual-intelligence
description: Converts an approved Global Dossiers editorial package and narration into a coherent visual direction and scene plan. Fern support is limited to reference analysis until its visual identity is defined and approved. Use for FASE B interpretation, scene planning, asset strategy, motion rationale and B-to-C handoff preparation.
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
- Structured visual sidecar contract: `TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.1.md`, schema `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json` and template `PHASE_B/VISUAL_PLANNING_V2/scene_visual_specs_template.v1.0.1.json`. Schema v1.0.1 adds an explicit runtime `composition_type` for approved scenes.
- For Global Dossiers workflow, storyboard, continuity, camera/motion and QC: `PHASE_B/VISUAL_PLANNING_V2/`.
- For Global Dossiers only: `VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md` and `VISUAL_MODELS/GLOBAL_DOSSIERS_VISUAL_MODELS_LIBRARY_v1.0.2.md`.
- Current A→B and B→C contracts and schemas.
- Existing episode assets, sources and rights records.

## Channel governance

### Global Dossiers

The episode intake selects exactly one of the five official Global Dossiers models and records the model lock before Phase A topic research begins. FASE B validates and applies that lock; it does not silently reselect or change it. Do not change the model per scene or chapter. FLAT VECTOR 2D is only a module inside MIXED MEDIA MOTION GRAPHICS.

If the episode has no model lock, ask the user to choose one of the five official models. If the selected model is incompatible with the chosen story, explain the mismatch and request an explicit user decision; never switch automatically.

### Fern Channel

**BLOCKED FOR VISUAL PRODUCTION — identity not defined or approved.** The current Fern playbook contains four source-derived functional families (documentary, cinematic, visual explanation and human material). These are provisional research observations only, not an approved visual identity. Until the Fern laboratory defines and the user approves its visual direction, do not create a Fern visual bible, select a style, prescribe palette/type/camera/motion rules, generate prompts or prepare a production handoff. The playbook may be used only for reference analysis. Never force Fern into the Global Dossiers five-model catalog.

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
2. Read the correct channel visual manual and existing episode configuration.
3. For Global Dossiers, verify the model lock created during episode intake. FASE B applies that model and cannot silently change it. If the lock is missing, request the user's choice. For Fern, stop visual production until its identity is explicitly defined and approved.
4. Before any visual planning, asset generation request, or prompt batch, run `scripts/validate_whisperx_alignment.py` against the current episode root and released A→B package. Require actual-audio transcription, complete word-level alignment and timestamps, reviewed uncertainty, resolved script/audio differences, and matching current audio/script/package hashes. Missing/stale/partial evidence blocks the whole B start. The image batch bridge repeats the gate before each MCP submission. Never edit approved audio or replace its transcript with script text.
4. Read the complete model manual. If only a condensed reference exists, mark the direction provisional and do not claim that the model is fully specified.
5. Create an episode Style Key when useful: an approved reference board/image plus a concise written specification of palette, materials, composition grammar, typography, lighting and texture. It supplements, never replaces, the model manual.
6. Consider a through-line object or recurring visual motif only when it naturally reinforces the narrative progression. Record its identity and state changes in the continuity bible; do not force one into every episode.
7. Read the full narration in context, identifying narrative function, visual claim, evidence requirements and viewer-comprehension need.
8. Segment into chapters, sequences, beats and scenes. These are distinct entities; do not collapse them into one list.
9. For each scene, define:
   - time range and exact narration anchor;
   - narrative/visual function;
   - visual claim and evidence requirement;
   - primary and supporting elements;
   - source assets or generation requirements;
   - composition hierarchy and spatial/layer plan;
   - motion rationale and intended viewer attention;
   - continuity constraints;
   - rights/provenance requirements;
   - acceptance criteria.
10. Decide which assets should be found, generated, transformed, composited or animated procedurally. For real people, places, products, institutions, documents and other fact-sensitive subjects, research reference assets before writing generation prompts; record source, context, identity confidence and rights status.
11. Define engine-neutral intent. Do not write provider-specific MCP calls into the visual plan.
12. For episodes using the proposed structured visual-execution path, author scene_visual_specs.json using explicit layer asset IDs, z-order, transforms, masks/depth, camera projection/frame/keyframes, transition parameters and text overlays with exact wording, authority, style and placement. Every scene marked APPROVED_FOR_PHASE_C must also carry a non-placeholder `composition_type` explicitly selected by Phase B as the runtime composition family/capability. Never infer it from `composition_id`, `visual_model_id`, `visual_method` or descriptive prose. Preserve original prose under source_intent; never convert descriptive text into executable structures.
13. Mark optional text/transition decisions explicitly as NOT_REQUIRED; unresolved requirements are BLOCKED, never silently defaulted.
14. Validate the sidecar with scripts/validate_scene_visual_specs.py, supplying the source scene plan, asset manifest and A→B handoff whenever available. This sidecar is additive and is not mandatory for legacy Vox B→C v1.1.0 deliveries.
15. Validate visual continuity, channel identity, source accuracy, legibility and timing against narration.
16. Submit the visual plan for approval. Do not create the B→C handoff until the authorized approval is recorded.

## Asset-generation planning

For generated stills, FASE B owns prompts, provider request, organization, review and visual approval. When the approved plan authorizes Google Flow, the orchestrator parses the preserved full `INSERT ALL SCENES` convention into sequential structured MCP requests of at most 20 scenes; it must not require manual copy/paste or per-image confirmation after the user approved the whole batch. Use only static `type=image`, the confirmed Nano Banana model, one variant, and `max_credits: 0`; stop on a positive quote or unexpected mode. Persist job state and use `NEEDS_REVIEW` for uncertain submissions, never blind retries. Obtain review/approval before using that exact still as an Image-to-Video base. This is an I2V-specific gate, not the universal animation path. Plan motion by scene as HOLD, procedural/code-driven 2D, 2.5D, true 3D, hybrid composition or selective I2V, according to the locked model and verified capability. Text-to-Video is not permitted; each I2V generation segment is limited to five seconds. Specify subject, composition, camera/view, environment, style constraints, aspect ratio, references, negative constraints and required separation. Do not claim that an image provider returns transparent layers unless verified.
For Google Flow, Codex is the MCP caller and must persist each real tool response through the staged journal CLI before proceeding; do not use an independent call sequence or claim Python callbacks invoke MCP. Continue automatically batch-to-batch after prior batch finalization, without per-image confirmation for an authorized batch. Stop for positive reported cost, an unrecognized result, wrong model, missing/ambiguous job association or unresolved download.

Use the additive FASE B `animation_manifest.csv` for execution strategy, separately from visual motion intent and the active B→C animation plan. Preserve source images, true file extension and hash; assign the official scene/asset filename and register generated items as `AI_GENERATED` / `PENDING_REVIEW`, with rights pending. Do not create a Core record without a real episode ID.

When independent movement is required, plan separate foreground assets or masks. Background removal/segmentation is a separate technical operation with edge-quality checks.

For generative video, use Image-to-Video only from an approved base still. Explain why deterministic motion is insufficient, specify a maximum five-second generation segment and motion constraints, and record cost/rights considerations. Do not use generated video by default for every scene; Text-to-Video is prohibited under current project rules.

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

For Global Dossiers/Vox only, once the editorial, final-audio, visual-plan and handoff gates are genuinely approved, use the Vox B→C Exporter v1.1.0 (`CORE/VOX_BC_EXPORTER_v1.1.0.md`). Run the read-only `--dry-run` audit first. Do not set `test_fixture=true` for production, do not generate approvals, and do not promote provisional timestamps or candidate assets. The exporter blocks unresolved rights, mismatched approval hashes, transcript drift, missing segments, missing WAVs and inconsistent scene/asset references. Fern must do not create a production handoff until its visual identity and handoff contract are separately defined and approved.

Use the current repository schemas and contracts. If a required schema is absent, mark the field as an extension proposal rather than silently inventing a canonical contract.

## Acceptance criteria

- Correct channel-specific visual governance applied.
- Global Dossiers: one approved model, consistently applied.
- Fern: production remains blocked until its visual identity is separately defined and approved; the playbook's four families are reference observations only.
- Every scene has a clear narrative function and narration anchor.
- Evidence-based visuals are traceable to sources.
- Generated assets are identified as generated, not authentic historical evidence.
- Timing fits the narration without changing approved audio.
- Assets have provenance and rights status.
- Motion has a documented reason; structured execution fields are explicit and do not originate from prose inference.
- For episodes opting into the structured visual-execution path, every scene has an explicit camera and layer specification; transition and text presence/absence are explicitly declared.
- Handoff is complete, versioned and explicitly approved.

## Validation and acceptance

A scene-plan review passes only when every planned scene has a stable scene ID, chapter/time anchor, exact narration excerpt or a documented unavailable-transcript state, narrative function, visual claim, evidence requirement, primary/supporting elements, source or generation route, composition/layer intent, motion rationale, continuity constraints, rights/provenance status and acceptance criteria. Confirm the episode-level channel rules before reviewing individual scenes. For Global Dossiers, verify one locked model ID across the episode; for Fern, verify that production is blocked until an identity decision is approved; do not treat the four reference families as an approved direction. Verify all scene intervals against measured chapter/audio duration when media is available. Any missing editorial fact must become a query to FASE A, not a visual invention.

## Example and acceptance test

Given an approved chapter containing a geographic claim, create one scene record that identifies the claim, links its source, specifies the map elements and geographic labels required, anchors it to the narration, and states how the viewer should understand the spatial change. The test passes only if the scene plan preserves the approved wording/meaning, identifies a factual source for the map and has a measurable review criterion for geographic accuracy and label legibility. This example does not authorize CARTOGRAPHIC EDITORIAL for Fern or lock a model without approval.

## Failure and recovery

Stop the B→C handoff when the A→B package is unapproved, audio identity is unresolved, a visual claim lacks required evidence, rights are unknown, channel governance is violated or a scene cannot be timed against available media. Record the exact scene/field, owner and query. Never silently fill the gap with generated imagery or change the approved narration.
