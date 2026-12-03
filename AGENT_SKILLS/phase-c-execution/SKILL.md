---
name: phase-c-execution
description: Executes an approved FASE B visual plan as a validated audiovisual production package, including asset preparation, timeline, engine routing, composition, animation, render and technical QC. Use for FASE C work after an explicit B-to-C approval.
---

# FASE C — Technical Execution

## Purpose and authority

Execute the approved B→C package faithfully. FASE C owns technical interpretation of approved executable intent, asset processing, timeline construction, engine selection, composition, animation, render, mux and technical QC.

FASE C must not change editorial meaning, the selected visual model or approved visual intent. If the plan is ambiguous or technically infeasible, create a formal query to FASE B.

Before FASE B begins, the FASE C technical operator performs the WhisperX audio-validation preflight; this does not initiate FASE C rendering. Before later B→C intake, revalidate the same released WhisperX package against every delivered chapter audio hash. Preserve the package and its transcript/alignment source artifacts in the delivery. Consume its word timings as received; do not substitute script-derived timing or modify/regenerate approved narration. If an audio hash differs, block intake and return the changed audio through the A→B gate and affected B planning.

## Read first

- Root `AGENTS.md`.
- Current B→C contract and schema. The Vox B→C v1.1.0 delivery remains operational; proposed Scene Composition v1.2.1 and `SCENE_VISUAL_EXECUTION_SPEC_v1.0.1.md` are additive design-time specifications, not replacements.
- `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json`, `scripts/validate_scene_visual_specs.py`, `scripts/export_phase_b_with_visual_specs.py` and `CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md`.
- FASE C importer/preflight/Production System documentation.
- `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md` — current source-compatibility and visual-sidecar integration report.
- `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md` — exact source hashes, persistent probe workspace and Windows wrapper.
- Engine registry and current capability evidence.
- `PHASE_C/ENGINE_CAPABILITY_GATES_v1.0.0.md`.
- `PHASE_C/ACTIVE_PRODUCTION_SYSTEM_CAPABILITY_BASELINE_v1.0.2.md`.
- `VISUAL_MODELS/VISUAL_MODEL_TECHNICAL_CAPABILITY_MATRIX_v1.0.0.md`.
- Selected visual model manual and approved scene plan.
- Asset manifest, rights/provenance and immutable audio references.

## Preconditions

- B→C package is approved and versioned.
- Model is locked.
- If the delivery declares structured visual execution, the `scene_visual_specs.json` file in the Phase B source-planning tree of the delivery archive is present, provenance-matched, and each required scene is `APPROVED_FOR_PHASE_C`. The legacy Vox B→C v1.1.0 path does not require this additive sidecar unless the handoff explicitly opts into it. The external v0.1.0 Visual Interpreter currently reports VISUAL_SPEC_MISSING when no per-scene visual spec is indexed.
- Required assets and rights states are recorded. Production intake must reject UNKNOWN, PENDING, BLOCKED, UNVERIFIED, NOT_VERIFIED, NOT_CLEARED and TEST_ONLY. The allow_synthetic_test_fixture=True override is test-only; it never establishes rights clearance.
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
7. For a new structured-sidecar B→C delivery, use `scripts/export_phase_b_with_visual_specs.py` against the Phase B source directory and exporter config. This candidate orchestrator creates an isolated staging copy, validates `scene_visual_specs.json` v1.0.1 against the A→B handoff, scene plan, asset manifest and asset-to-scene links, prepares one native runtime visual-spec file per scene plus `visual_spec_mapping.json`, adds explicit scene paths, and invokes the Vox exporter so the same files feed the Visual Handoff Index and are packaged. It must leave the original Phase B source untouched and verify the index/mapping/spec hashes. This combined path passed Core Tests #774 (153/153 Windows and Ubuntu) and Agent Skills Validation #569 (all jobs). The exact external source probe is still pending: the exact Preflight v0.2.2 ZIP must be reattached. Use `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md`; it validates mapping/spec hashes, applies v1.3/v1.4 only to the extracted hash-verified Execution Core copy, runs that copy's TESTS suite and passes `visual_specs_dir` plus `visual_spec_mapping` into both runtime passes. For an already-exported legacy ZIP, `scripts/prepare_runtime_visual_specs.py` remains a separate preparation command; it does not retroactively update the ZIP's Visual Handoff Index. Every approved scene must have a non-placeholder explicit `composition_type`; never infer it from `composition_id` or prose. The v1.4 runtime patcher extends the existing v0.1.0 native visual-spec loader and Execution Core; it does not create a parallel interpreter. Run its read-only audit first. The pristine v0.1.0 and v1.0.2 source packages do not contain first-class `visual_intent` or structured `text_overlays`; the v1.3 semantic bridge is a separate prerequisite patch. Apply v1.4 only to a separately backed-up, hash-verified source tree that demonstrably carries all v1.3 markers, then run the complete target TESTS suite. Do not claim either patch is installed in the user's Windows runtime. Execute with both --visual-specs-dir and --visual-spec-mapping. Missing capabilities for masks, alpha, depth, parallax, 3D, perspective, camera/layer keyframes or text must block rather than silently downgrade. `render_ready` remains false.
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


## Rights and source-probe guard

Do not interpret an external Asset Registry render_eligible flag as legal clearance. Read `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md` and `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md`. The source probe uses a no-command synthetic adapter and must stop at COMPOSITION_PLAN_VALIDATED_NOT_RENDERED. Never pass a TEST_ONLY asset package to a real renderer.
