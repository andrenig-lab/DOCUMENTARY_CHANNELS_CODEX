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
- Proposed engine-neutral composition mapping: `TOOL_CONTRACTS/SCENE_COMPOSITION_SCHEMA_v1.0.0.md` and `TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.0.0.csv` (neither is the active B→C contract).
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
10. Validate visual continuity, channel identity, source accuracy, legibility and timing against narration.
11. Submit the visual plan for approval. Do not create the B→C handoff until the authorized approval is recorded.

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
- continuity notes;
- unresolved editorial queries;
- visual QC checklist;
- approval and B→C handoff manifest.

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
- Motion has a documented reason.
- Handoff is complete, versioned and explicitly approved.
