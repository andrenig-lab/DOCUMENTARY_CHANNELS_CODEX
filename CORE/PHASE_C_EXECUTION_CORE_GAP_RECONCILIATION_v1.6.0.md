# FASE C Execution Core Gap Reconciliation — v1.6.0

**Date:** 2026-12-01  
**Status:** Visual Handoff Index is implemented in the Vox exporter; structured per-scene runtime-spec preparation is implemented and separately validated. The bridge between the structured Phase B sidecar and the exporter's index/package is not yet a single automated operation.  
**Supersedes:** v1.5.0 as the current gap/status report.  
**Authority:** first conversation and `DECISIONS/PROJECT_DECISION_LEDGER.md`. User-owned source ZIPs remain outside Git and are not modified.

## 1. Verified repository components

### 1.1 Visual Handoff Index — implemented in the exporter

The current `CORE/documentary_core/adapters/vox_bc_export.py` imports and calls `build_visual_handoff_index()` during package construction.

It:
- reads existing per-scene JSON specifications from `planning/visual_specs/`;
- validates scene/spec identity, paths, layer IDs, layer asset references and keyframe timing;
- writes `vox_source/plans/VISUAL_HANDOFF_INDEX.json`;
- copies per-scene specs into `vox_source/plans/visual_specs/`;
- adds each scene's `visual_spec_path` to the normalized scene plan;
- records the index path, status, readiness and hashes in the delivery manifest/audit;
- blocks a non-test production export unless the index is COMPLETE;
- permits an incomplete index only for explicitly marked synthetic test fixtures, with a warning.

The index builder itself never invents layers, keyframes, camera moves or visual decisions.

### 1.2 Structured Phase B sidecar → native runtime specs — implemented separately

The repository also contains:
- `CORE/documentary_core/adapters/scene_visual_specs_v1_0.py`;
- `scripts/validate_scene_visual_specs.py`;
- `scripts/prepare_runtime_visual_specs.py`;
- `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json` (explicit `composition_type` required for approved scenes);
- `CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md`;
- `PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py`.

The adapter validates the structured sidecar against the scene plan, asset manifest/asset-scene links, A→B handoff, episode, channel, locked visual model, scene timing, approval state and an explicit non-placeholder `composition_type`. It writes one native runtime visual-spec JSON per scene and a scene-to-file mapping. It preserves the full authored scene, exact text overlays and original camera/layer keyframes, and emits explicit engine capability requirements.

The exact Execution Core v0.1.0 archive used for source compatibility is:
`febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.

The isolated exact-source validation report records 44/44 pristine tests and 52/52 tests after the v1.4 runtime changes, plus synthetic Visual Interpreter/Composition Engine smoke checks. The run remained pre-render. See `CORE/SCENE_VISUAL_SPECS_RUNTIME_BRIDGE_VALIDATION_REPORT_v1.0.0.md`.

## 2. Integration gap — still open

These two capabilities are not yet joined into one automated export operation.

Current behavior:
1. The Vox exporter builds its index from per-scene files already present in `planning/visual_specs/`.
2. The structured sidecar adapter is a separate preparation command. Its documented invocation writes native runtime specs and a mapping into a separate output directory.
3. The exporter does not currently invoke that adapter from `planning/scene_visual_specs.json`, nor does the documented exporter test prove that a structured sidecar is converted, indexed, packaged with its mapping and then consumed by the patched Execution Core as one continuous flow.

Therefore, the existence of both components does not yet prove that a Phase B structured sidecar automatically becomes a COMPLETE Visual Handoff Index in the exported ZIP. Do not describe the integration as complete.

## 3. Timestamp basis and measured audio — project-owned gates already exist

The external Preflight v0.2.2 warnings described in v1.5.0 remain accurate for that external package: it does not infer timestamp basis or compare scene timing against measured WAV duration.

DOCUMENTARY_CHANNELS now enforces those checks before export:
- `visual_planning_v2.py` requires `timestamp_basis=CHAPTER_LOCAL_SECONDS`;
- it rejects scenes whose end time exceeds the measured chapter duration supplied by the exporter;
- `vox_bc_export.py` measures each PCM WAV from frame count/sample rate;
- transcript segments are checked against measured chapter duration;
- explicitly referenced transcript segments are checked against their scene intervals;
- exact narration text must match the referenced transcript segments;
- unassigned transcript segments are rejected.

Regression tests include:
- `test_rejects_scene_beyond_measured_chapter_duration`;
- `test_rejects_non_chapter_local_timebase`;
- `test_transcript_segment_outside_scene_timing_blocks_export`;
- `test_unassigned_transcript_segment_blocks_export`.

These are project-owned pre-export controls. They do not make the external Preflight itself more capable, and they do not prove target-Windows or real-episode behavior.

## 4. What the v1.5 exact-source probe did and did not prove

The v1.5 probe used a synthetic Vox B→C artifact that did not yet contain a complete Visual Handoff Index or per-scene visual specs. The exact external source therefore reported:
- `VISUAL_HANDOFF_INDEX.json` missing;
- `VISUAL_SPEC_MISSING` for both scenes;
- no explicit layers/keyframes in the composition plan;
- final state `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`.

That result remains valid for that specific tested ZIP. It must not be reused as a claim about the later Visual Handoff Index implementation.

The later structured-runtime report separately validates the adapter and exact-source behavior in an isolated patched copy, but its exporter fixture did not contain an opted-in `scene_visual_specs.json`. No single exact-source test yet proves the full structured-sidecar → exporter → index/mapping → Execution Core path.

## 5. Orchestration candidate and remaining validation

An initial repository orchestration candidate has now been added at `scripts/export_phase_b_with_visual_specs.py`, with integration tests in `CORE/tests/test_structured_sidecar_export.py`. It stages a copy of the Phase B source, validates the v1.0.1 sidecar, prepares per-scene runtime specs/mapping, adds scene spec paths, invokes the existing Vox exporter and verifies the resulting ZIP's COMPLETE index and per-scene hashes. The exporter now records the mapping path/hash in its manifest/audit. This candidate has not yet been executed by CI or locally in this session; do not call the integrated path validated until its tests pass.

The explicit `composition_type` requirement was added after code inspection showed that the Visual Handoff Index requires this field while the earlier sidecar schema did not define it. It is now an authored Phase B field; it must never be inferred from `composition_id`, model identity, visual method or prose.

The remaining validation task is to:
1. reads the Phase B source package without modifying it;
2. validates `scene_visual_specs.json` against the approved A→B handoff, scene plan, asset manifest and shared-asset links;
3. prepares native per-scene runtime specs and the mapping in an isolated staging copy;
4. adds explicit per-scene spec paths to the staged scene plan;
5. invokes the existing Vox exporter so the generated specs are copied into `vox_source/plans/visual_specs/` and the Visual Handoff Index is built from those exact files;
6. includes the runtime mapping in the B→C package and records its path/hash in the manifest/audit;
7. verifies the index is COMPLETE and its per-scene hashes match the packaged specs;
8. passes that exact exported synthetic ZIP through the exact Preflight v0.2.2 and patched Execution Core v0.1.0 source packages;
9. verifies that the Visual Interpreter and Composition Engine receive the intended layers, camera, text overlays and keyframes, with `render_ready=false`.

The orchestration must preserve original audio/assets and leave the input Phase B source untouched. If the structured sidecar is absent, invalid, unapproved, mismatched or incomplete, fail closed for production export. Do not infer missing visual decisions from prose.

## 6. Explicit limits

- The exact external Preflight/Execution Core ZIPs remain user-owned inputs outside Git.
- The updated combined source probe still requires one full rerun against the exact ZIPs after the new bridge/orchestration is implemented.
- The PowerShell wrapper has not been run on the user's Windows machine.
- No target-Windows installation, renderer, animation, mux, real episode, final MP4 or audiovisual QC is claimed.
- Do not start Codex or production rendering until the user explicitly authorizes that transition.
