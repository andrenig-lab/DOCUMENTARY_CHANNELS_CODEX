# FASE C Execution Core Gap Reconciliation — v1.6.0

**Date:** 2026-12-01  
**Status:** SUPERSEDED by `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.7.0.md` (2026-12-01). This version is retained as historical context. Its statement that the Preflight v0.2.2 ZIP was unavailable is outdated; the exact ZIP is present in the active working session. The official combined harness remains pending for a different reason: the active local runtime has no executable checkout of the repository source tree.  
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
- blocks a production export unless the index is COMPLETE when structured visual execution is opted into by a Phase B sidecar or authored per-scene spec files; legacy B→C v1.1.0 deliveries without structured opt-in remain valid without an index;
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

## 2. Integration gap — candidate added, validation open

Current behavior:
1. The Vox exporter builds its index from per-scene files already present in `planning/visual_specs/`.
2. The structured sidecar adapter can prepare native runtime specs and a mapping.
3. The new `scripts/export_phase_b_with_visual_specs.py` candidate stages a copy of the Phase B source, invokes the adapter, adds per-scene paths, runs the Vox exporter, and verifies the packaged index/mapping/spec hashes.
4. Integration tests for complete export, unapproved scenes, timing drift, source immutability and the structured package validator have passed Core Tests run #790 (153/153 Windows and 153/153 Ubuntu).

Therefore, the repository orchestration path is now covered by Core Tests, including complete index/mapping/hash checks and legacy compatibility. Do not describe external runtime compatibility as complete until the exact exported synthetic ZIP has been inspected by the patched Execution Core.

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

An initial repository orchestration candidate has been added at `scripts/export_phase_b_with_visual_specs.py`, with integration tests in `CORE/tests/test_structured_sidecar_export.py`. It stages a copy of the Phase B source, validates the v1.0.1 sidecar, prepares per-scene runtime specs/mapping, adds scene spec paths, invokes the existing Vox exporter and verifies the resulting ZIP's COMPLETE index and per-scene hashes. The exporter records the mapping path/hash in its manifest/audit. Core Tests run #790 / 46635907572 passed **153/153 on Windows and 153/153 on Ubuntu**, including the structured sidecar export, legacy export without structured opt-in, unindexed-spec rejection, source immutability and structured package-validator checks. Agent Skills Validation run #580 / 46635907566 passed all three jobs.

The explicit `composition_type` requirement was added after code inspection showed that the Visual Handoff Index requires this field while the earlier sidecar schema did not define it. It is now an authored Phase B field; it must never be inferred from `composition_id`, model identity, visual method or prose.

The CI artifact from run #774 is now available as `vox-bc-export-structured-sidecar.zip` (inner ZIP SHA-256 `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`, 85,835 bytes). It contains 35 entries and two approved scene specs; the Visual Handoff Index is COMPLETE, and manifest/audit/index/mapping/spec/audio hashes were independently checked. No MP4 or render output is present.

The source-probe harness `CORE/scripts/verify_vox_export_against_fase_c.py` now:
- validates the structured package's mapping path/hash, scene IDs, provenance, chapter/timing, explicit `composition_type`, and per-scene spec hashes;
- applies the v1.3 Visual Intent and v1.4 Structured Visual Specs bridges only to the extracted, hash-verified Execution Core source copy;
- runs that extracted source package's `TESTS` suite;
- passes `visual_specs_dir` and `visual_spec_mapping` into both runtime passes and checks the structured-spec attachment stage.

The remaining validation task is to:
1. obtain the exact Preflight v0.2.2 source ZIP, which is not present in the active workspace or the searched Library results;
2. run the updated source probe using the verified structured-sidecar ZIP and the exact Execution Core v0.1.0 ZIP (SHA-256 `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`);
3. inspect the patched Visual Interpreter and Composition Engine outputs for the authored layers, camera, text overlays and keyframes, and verify no `VISUAL_SPEC_MISSING` warnings;
4. keep `render_ready=false`; this probe does not execute a renderer or produce a final video.

The orchestration must preserve original audio/assets and leave the input Phase B source untouched. If the structured sidecar is absent, invalid, unapproved, mismatched or incomplete, fail closed for production export. Do not infer missing visual decisions from prose.

## 6. Explicit limits

- The exact external Preflight/Execution Core ZIPs remain user-owned inputs outside Git.
- The updated combined source probe has not yet been run against the exact ZIPs; the Preflight v0.2.2 ZIP must be reattached before the full probe can execute.
- The PowerShell wrapper has not been run on the user's Windows machine.
- No target-Windows installation, renderer, animation, mux, real episode, final MP4 or audiovisual QC is claimed.
- Do not start Codex or production rendering until the user explicitly authorizes that transition.


> **Supersession notice — 2026-12-01:** This report is retained for history. Use v1.7.0 for the current exact-source, rights-gate and renderer-compatibility status. In particular, the Preflight v0.2.2 ZIP is now present; the remaining exact-harness obstacle is the missing executable local repository checkout, not a missing user package.
