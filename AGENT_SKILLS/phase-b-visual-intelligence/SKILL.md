---
name: phase-b-visual-intelligence
description: Converts an approved editorial package and narration into a coherent, approved visual direction and scene plan for one documentary episode. Use for FASE B visual interpretation, scene planning, asset strategy, motion rationale and B-to-C handoff preparation.
---

# FASE B — Visual Intelligence

## Purpose and authority

Interpret the approved editorial material visually. FASE B owns the episode's visual model, visual bible, beats, scenes, asset strategy, composition intent, motion rationale, continuity and visual approval.

FASE B does not rewrite the thesis, claims, script or approved narration. Editorial corrections return to FASE A through a formal query.

## Read first

- Root `AGENTS.md`.
- `VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md`.
- Current channel-specific visual manual and the selected model's manual.
- Current A→B and B→C contracts and schemas.
- Existing episode assets and source/rights records.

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
2. Read the channel's visual identity manual. Do not import rules from another channel.
3. Select exactly one official visual model for the episode and record its version and approval. Lock it for the episode.
4. Read the selected model manual and build the episode visual bible.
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
10. Validate visual continuity, model consistency, source accuracy, legibility and timing against narration.
11. Submit the visual plan for approval. Do not create the B→C handoff until the authorized approval is recorded.

## Asset-generation planning

For generated images, specify subject, composition, camera/view, environment, style constraints, aspect ratio, references, negative constraints and required separation. Do not claim that an image provider returns transparent layers unless verified.

When independent movement is required, plan separate foreground assets or masks. Background removal/segmentation is a separate technical operation with edge-quality checks.

For generative video, explain why deterministic motion is insufficient, specify required duration and motion constraints, and record cost/rights considerations. Do not use generated video by default for every scene.

## Motion planning

Motion must serve narrative comprehension, evidence emphasis, spatial explanation or continuity. Define start/end state, duration, easing/trajectory intent, depth/parallax requirements and synchronization anchor. Avoid repetitive camera zooms and decorative motion without narrative purpose.

## Output

Produce versioned:
- episode visual-model selection and lock;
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

- One approved model per episode, consistently applied.
- Every scene has a clear narrative function and narration anchor.
- Evidence-based visuals are traceable to sources.
- Generated assets are identified as generated, not authentic historical evidence.
- Timing fits the narration without changing approved audio.
- Assets have provenance and rights status.
- Motion has a documented reason.
- Handoff is complete, versioned and explicitly approved.
