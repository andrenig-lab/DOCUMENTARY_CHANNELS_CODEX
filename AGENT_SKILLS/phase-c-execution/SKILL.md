---
name: phase-c-execution
description: Executes an approved FASE B visual plan as a validated audiovisual production package, including asset preparation, timeline, engine routing, composition, animation, render and technical QC. Use for FASE C work after an explicit B-to-C approval.
---

# FASE C — Technical Execution

## Purpose and authority

Execute the approved B→C package faithfully. FASE C owns technical interpretation of approved executable intent, asset processing, timeline construction, engine selection, composition, animation, render, mux and technical QC.

FASE C must not change editorial meaning, the selected visual model or approved visual intent. If the plan is ambiguous or technically infeasible, create a formal query to FASE B.

## Read first

- Root `AGENTS.md`.
- Current B→C contract and schema. The Vox B→C v1.1.0 delivery remains operational; proposed Scene Composition v1.2.1 and `SCENE_VISUAL_EXECUTION_SPEC_v1.0.0.md` are additive design-time specifications, not replacements.
- `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.0.schema.json`, `scripts/validate_scene_visual_specs.py` and `CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md`.
- FASE C importer/preflight/Production System documentation.
- Engine registry and current capability evidence.
- `PHASE_C/ENGINE_CAPABILITY_GATES_v1.0.0.md`.
- `PHASE_C/ACTIVE_PRODUCTION_SYSTEM_CAPABILITY_BASELINE_v1.0.2.md`.
- `VISUAL_MODELS/VISUAL_MODEL_TECHNICAL_CAPABILITY_MATRIX_v1.0.0.md`.
- Selected visual model manual and approved scene plan.
- Asset manifest, rights/provenance and immutable audio references.

## Preconditions

- B→C package is approved and versioned.
- Model is locked.
- If the delivery declares structured visual execution, the `scene_visual_specs.json` file in the Phase B source-planning tree of the delivery archive is present, provenance-matched, and each required scene is `APPROVED_FOR_PHASE_C`. The legacy Vox B→C v1.1.0 path does not require this additive sidecar unless the handoff explicitly opts into it.
- Required assets and rights states are recorded.
- Audio files match approved hashes or are explicitly validated by the current contract.
- Paths are safe and package structure passes preflight.

Do not execute a package that fails mandatory preflight or approval gates.

## Workflow

1. Import the original delivery without modifying it; preserve the source ZIP and hash.
2. Run structural preflight and record all warnings/errors.
3. Register assets and validate file existence, media type, hash, dimensions, alpha channel, duration and provenance as applicable.
4. Measure audio using FFprobe. Build timeline from measured media duration/timebase and approved time anchors.
5. Verify audio immutability against the approved source. Never trim, accelerate, stretch, reorder or replace approved narration to fit visuals.
6. Interpret visual intent and map it to executable composition instructions. Preserve unrecognized descriptive fields and report them; do not fabricate camera or animation commands.
7. If the handoff opts into structured visual execution, validate the preserved source sidecar file in the Phase B source-planning tree of the delivery archive with `scripts/validate_scene_visual_specs.py`, supplying `--scene-plan vox_source/phase_b_planning/planning/scene_plan_v2.csv`, `--asset-manifest planning/asset_manifest.csv` and `--handoff vox_source/phase_b_planning/handoff/a_to_b_handoff.json`. Verify episode/channel/handoff IDs, scene IDs, chapter-local times and every layer/mask asset ID; also compare scene intervals with measured WAV durations. Then call `attach_structured_visual_specs` from `documentary_core.adapters.scene_visual_specs_v1_0` with the canonical source scene rows and authoritative episode/channel/handoff/model IDs. Stop if the adapter rejects any scene. The v1.4 bridge patcher can preserve the attached object through the Visual Interpreter and Composition Engine, but its status remains `PRESERVED_NOT_EXECUTED`. Run its read-only audit first; apply only to a separately backed-up, version-verified v1.3-patched Production System, then run the complete target TESTS suite. Resolve every asset ID through the Asset Registry. A valid schema is not proof of renderer capability.
8. Query the engine registry for capabilities required by the scene: 2D, alpha layers, masks, 2.5D/parallax, 3D geometry, camera, lighting, generative video, codecs, resolution and audio handling.
9. Select only an engine with verified compatible capabilities, availability and acceptable cost. No silent fallback.
10. Build a deterministic composition plan and preview.
11. Validate scene timing, safe margins, text, layers, occlusion, continuity and audio sync.
12. Render using an explicitly selected quality/performance profile.
13. Probe output, inspect representative frames/contact sheets and audio, and run technical QC.
14. Record render artifacts, environment, engine versions, settings, hashes, logs and QC report.

## Execution modes

- **2D:** Remotion/React, SVG, CSS or another verified 2D compositor.
- **2.5D:** layered assets, z-order, masks/depth maps and camera transforms; verify parallax and occlusion.
- **3D:** real geometry, materials, lights and camera in Blender/Three.js or another verified engine. A zoom on a flat image is not true 3D.
- **Generative video:** optional provider operation for motion that cannot reasonably be achieved procedurally or is explicitly required by approved intent.
- **Media finishing:** Python orchestration and FFmpeg/FFprobe where appropriate.

These are candidate paths, not assumed installed capabilities. Probe the actual host before use.

## QC

At minimum check:
- full duration and frame rate;
- frame dimensions and aspect ratio;
- audio presence, duration, channel layout and hash/integrity expectations;
- missing media, black/frozen frames and broken transitions;
- clipped text, safe margins and readability;
- incorrect or missing layers;
- visual-model consistency;
- motion continuity and scene timing;
- source/provenance and rights records;
- output hashes and reproducibility metadata.

## Output

Deliver a machine-readable execution report, render(s), preview(s), QC report, logs, source/engine manifests and unresolved issues. Do not label a render approved until the authorized review is recorded.

## Failure handling

Stop or mark partial on missing assets, invalid hashes, unsupported capabilities, quota/cost threshold, audio mismatch, failed render or QC rejection. Preserve failed-job evidence and ask the owning phase for the correction.

## Example and acceptance test

Given one approved B→C scene package, preserve and hash the original ZIP, run the active preflight, validate asset references, measure the chapter audio with FFprobe, build a timeline from the measured timebase, and generate a preview plus QC report. The test passes only if the importer/preflight accepts the package, every referenced asset is verified, narration remains unchanged and the report records the actual engine/version and measured output properties.

## Validation and recovery

Treat structural preflight, measured-media validation, render success and human audiovisual approval as separate gates. A synthetic fixture or successful composition plan is not production homologation. On any mismatch, preserve logs and artifacts, mark the execution failed/partial, and query FASE B or the asset owner without silently changing the approved visual plan.
