# FASE C Structured Visual Source Probe Runbook — v1.1.0

**Date:** 2026-12-01  
**Status:** Exact source inputs and package integrity verified; combined harness reviewed but not yet executed end-to-end in the active local runtime.  
**Authority:** first conversation and `DECISIONS/PROJECT_DECISION_LEDGER.md`.  
**Purpose:** run the exact user-supplied Delivery Preflight v0.2.2 and Execution Core v0.1.0 against the structured-sidecar B→C package produced by DOCUMENTARY_CHANNELS.  
**Scope:** pre-render compatibility only. This probe does not render, animate, mux or approve a production episode.

## 1. Exact source packages and integrity

Keep original source ZIPs outside the repository. The probe verifies their hashes, extracts working copies into an empty workspace, and patches only the extracted Execution Core copy. It never edits the original ZIPs or installs patches on the user's Windows runtime.

| Package | Required SHA-256 | Current availability |
|---|---|---|
| `AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip` | `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2` | Present at `/mnt/data/source_probe_inputs/AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip` |
| `FASE_C_EXECUTION_CORE_v0.1.0.zip` | `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3` | Present at `/mnt/data/source_probe_inputs/FASE_C_EXECUTION_CORE_v0.1.0.zip` |

The probe now targets a structured Visual Handoff package. It requires `structured_visual_execution=true`, `visual_handoff_status=COMPLETE`, a Visual Handoff Index, a runtime mapping and one native runtime spec per scene. A legacy B→C package without structured opt-in is intentionally not accepted by this particular probe.

## 2. Exact structured-sidecar delivery artifact

The passing Core Tests run #774 / 46635321189 produced the outer CI artifact `vox-bc-export-synthetic-Linux.zip`. It contains the inner delivery ZIP:

`vox-bc-export-structured-sidecar.zip`

The inner ZIP is the file to pass to `--delivery-zip`, not the outer CI artifact archive.


- Inner ZIP SHA-256: `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`
- Size: 85,835 bytes
- Entries: 35
- Scenes: 2
- Structured visual execution: true
- Visual Handoff Index: COMPLETE
- Both scene specs: APPROVED_FOR_PHASE_C, with explicit non-placeholder `composition_type`
- Mapping SHA-256: `e7939f7361e2a6acec25767f786582e1010e51d4700ff3d396d4dcddecac8789`
- Index SHA-256: `885578f613517d0ef4837608e6185ac7b98b8b2bc30bf74cf097437dbf04954c`
- Chapter audio hash: independently verified against the packaged WAV
- Rendered video files: none

The artifact is synthetic test data, not a real episode or production approval. The source Phase B tree is preserved by the orchestration candidate; the integration test checks that the source sidecar and narration WAV are not modified.

## 3. What the updated probe does

The current `CORE/scripts/verify_vox_export_against_fase_c.py` performs these steps:

1. Verify the structured B→C ZIP, test-only classification, manifest and audit.
2. Verify the Visual Handoff Index hash, COMPLETE status, mapping path/hash, scene ID correspondence, per-scene spec hashes, provenance, chapter/timing and explicit `composition_type`.
3. Run the exact Delivery Preflight v0.2.2 against the extracted delivery.
4. Verify the exact Execution Core v0.1.0 source ZIP hash and extract a working copy.
5. Apply `PHASE_C_EXECUTION/PATCHES/apply_visual_intent_bridge.py` to the extracted source copy.
6. Apply `PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py` to that same copy; v1.4 requires the v1.3 bridge markers.
7. Run the extracted Execution Core `TESTS` suite.
8. Import the patched Execution Core and pass the packaged `visual_specs_dir` and `visual_spec_mapping` into both capability-discovery and composition-validation passes.
9. Record the structured-spec attachment stage, Visual Interpreter warnings, Composition Engine result and `render_ready` state in `probe_report.json`.

All patch operations are confined to the extracted temporary/workspace copy. The original ZIPs and the user's installed Windows files remain unchanged.

## 4. Windows invocation

Prerequisites: Python 3.11+ and FFprobe available on PATH. Use a new, empty workspace directory. The exact Preflight and Execution Core ZIPs are present in the current working session under `/mnt/data/source_probe_inputs/`.

PowerShell wrapper:

```powershell
.\CORE\scripts\run_fase_c_source_probe.ps1 `
  -DeliveryZip "D:\TEST_ARTIFACTS\vox-bc-export-structured-sidecar.zip" `
  -PreflightZip "D:\USER_SOURCE_PACKAGES\AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip" `
  -ExecutionCoreZip "D:\USER_SOURCE_PACKAGES\FASE_C_EXECUTION_CORE_v0.1.0.zip" `
  -Workspace "D:\TEST_ARTIFACTS\FASE_C_STRUCTURED_SOURCE_PROBE"
```

Equivalent Python invocation:

```powershell
python .\CORE\scripts\verify_vox_export_against_fase_c.py `
  --delivery-zip "D:\TEST_ARTIFACTS\vox-bc-export-structured-sidecar.zip" `
  --preflight-zip "D:\USER_SOURCE_PACKAGES\AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip" `
  --execution-core-zip "D:\USER_SOURCE_PACKAGES\FASE_C_EXECUTION_CORE_v0.1.0.zip" `
  --workspace "D:\TEST_ARTIFACTS\FASE_C_STRUCTURED_SOURCE_PROBE"
```

The workspace must be empty. With `--workspace`, the probe preserves:
- extracted Preflight source;
- extracted Execution Core source before/after the bridge patches;
- extracted structured B→C delivery;
- Preflight report;
- patcher output and extracted Execution Core test-suite output;
- capability-discovery and composition-validation run folders;
- synthetic adapter declaration;
- final `probe_report.json`.

Without `--workspace`, the probe uses a temporary directory that is deleted after completion.

## 5. Expected checks — not yet observed on the exact external source

The following are acceptance criteria for the upcoming run, not claims that it has already passed:

- Preflight v0.2.2 accepts the structured B→C package.
- Both source bridge patchers apply cleanly to the exact extracted Execution Core source.
- The extracted source TESTS suite passes after patching.
- The structured visual-spec attachment stage reports `RUNTIME_VISUAL_SPECS_ATTACHED_NOT_EXECUTED` for the two scenes.
- Visual Interpreter resolves both per-scene specs and does not report `VISUAL_SPEC_MISSING`.
- Composition validation receives the authored layers, camera/keyframes and text overlays; warnings about absent explicit layers/keyframes should not remain if the source spec supplies them.
- Final state remains pre-render, e.g. `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, with `render_ready=false`.

A synthetic adapter is only a no-command capability declaration. It is not an engine and cannot render.

## 6. Previous baseline result — applies only to the older legacy test ZIP

The v1.0.0 probe used a different synthetic B→C package without a complete Visual Handoff Index or per-scene specs. That exact package produced:
- `VISUAL_HANDOFF_INDEX.json` missing;
- `VISUAL_SPEC_MISSING` for both scenes;
- no explicit layers/keyframes in the composition plan;
- final state `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`.

That historical result remains valid for that specific older ZIP. Do not transfer its missing-spec findings to the new structured-sidecar artifact before the updated exact-source probe has run.

## 7. Rights and execution limits

The external Execution Core v0.1.0 Asset Registry previously treated a non-empty `license_status=TEST_ONLY` as render-eligible. That is not legal clearance. The project-owned importer preserves `rights_clearance_gate_passed=false` for synthetic fixtures, and the probe must keep `render_ready=false`.

No renderer, animation, mux, final MP4, human audiovisual QC, target-Windows/GPU homologation or real-episode approval is performed. Do not patch the user-owned source ZIPs. Do not treat a passing source probe as production-ready or legally cleared.

## 8. Partial exact-source execution record — 2026-12-01

The exact source archives and synthetic delivery were present in the active working session and their SHA-256 values matched the required hashes:

- Delivery Preflight v0.2.2: `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2`.
- Execution Core v0.1.0: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.
- Structured B→C synthetic delivery: `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`.

Observed in the isolated working copy (Python 3.13):

1. Preflight v0.2.2 tests: **6/6 passed**.
2. Preflight v0.2.2 against the structured delivery with its normal approval requirement: **passed**; 1 chapter, 2 scenes, 1 asset and 2 transcript segments. The report confirmed the audio and asset hashes and did not modify either source file.
3. Pristine Execution Core v0.1.0 tests: **44/44 passed**.
4. A baseline Execution Core run imported the package, validated the Asset Registry, built the measured timeline, interpreted both scenes and passed the asset-eligibility and composition gates when supplied a no-command synthetic capability declaration. Result: `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`. This declaration is not a renderer.
5. The pristine importer reported its root-level `VISUAL_HANDOFF_INDEX.json` as missing because the package stores the index under `vox_source/plans/`. Separately, the native Visual Interpreter did resolve both scene specifications through their `visual_spec_path` references and preserved the authored layers and keyframes without warnings.
6. The pristine runtime output did **not** preserve the structured `text_overlays` / `structured_visual_spec` fields or expose the new `structured_visual_specs` attachment stage and scene-indexed animation/visual-intent bridge. This is the concrete reason the v1.3 Visual Intent and v1.4 Structured Visual Specs bridges remain necessary.

This is a **partial baseline execution**, not a pass of the complete source-probe harness. The project-owned B→C rights gate and the two bridge patchers have not yet been executed together by the harness. The external Asset Registry's `render_eligible` flag is not legal clearance. No renderer, animation, mux or final audiovisual QC was run. Original ZIPs were not modified.

## 9. Isolated bridge-integration reproduction — 2026-12-01

The source archives were present in the active working session and their SHA-256 values matched the pinned values in this runbook:

- Preflight v0.2.2: `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2`.
- Execution Core v0.1.0: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.
- Structured-sidecar B→C delivery: `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`.

A new isolated working copy was created from the pinned Execution Core ZIP. The v1.3 Visual Intent and v1.4 Structured Visual Specs bridge logic was reproduced locally from the corresponding repository patcher definitions and applied only to that copy. The repository source ZIPs and user-owned source archives were not modified.

Results:

1. Preflight v0.2.2 unit tests: **6/6 passed**.
2. Preflight had already accepted the exact structured-sidecar delivery: 1 chapter, 2 scenes, 1 asset and 2 transcript segments; audio and asset hashes matched.
3. Execution Core after both local bridge reproductions: **54/54 unit tests passed**.
4. The patched Core completed import, Asset Registry, explicit runtime visual-spec mapping, measured timeline, Visual Interpreter, asset eligibility and composition validation. Result: `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`.
5. Both scenes received their runtime specs. The Visual Execution Plan and Composition Manifest preserved each scene's authored layer, keyframes, text overlay and structured sidecar status. Each scene had one text overlay, one layer and two keyframes in this fixture.
6. The selected adapter was deliberately a **no-command synthetic capability declaration**, not a renderer. It was used only to let the pre-render composition gate complete. No animation, render, mux or audiovisual QC occurred.
7. The importer still reports the Visual Handoff Index as missing at its expected root location; the package stores it at `vox_source/plans/VISUAL_HANDOFF_INDEX.json`. The direct mapping was passed explicitly to this probe, so this run does not prove that the importer discovers or consumes the nested index automatically.
8. The fixture's asset has `license_status=TEST_ONLY`. Asset Registry eligibility and hash-bound fixture approval do **not** constitute legal rights clearance or a real-episode approval.

**Important validation boundary:** this was a local reproduction of the two bridge transformations and their regression behavior, not execution of the repository's exact combined probe script `CORE/scripts/verify_vox_export_against_fase_c.py`. That script invokes the project-owned Vox B→C validator and asserts the synthetic/test-only rights boundary. It remains the next exact-source validation to run. Do not mark the entire integration or Stage 3 production-homologated based on this reproduction.


## 10. Follow-up source audit — 2026-12-01

The exact combined harness and its supporting repository files were fetched and reviewed from branch `architecture/portable-agent-skills`. The exact harness is `CORE/scripts/verify_vox_export_against_fase_c.py`; it invokes the project-owned `CORE/documentary_core/adapters/vox_bc_v1_1.py`, applies both repository patchers verbatim to the extracted Execution Core copy, runs that copy's TESTS suite, and asserts that the synthetic fixture remains `synthetic_test_fixture=true` with `rights_clearance_gate_passed=false`. It then uses a no-command capability-only adapter and explicitly stops at composition validation.

The exact combined harness has **not** been executed in this active local runtime. The working directory contains the user-supplied source ZIPs and isolated extracted package copies, but it does not contain a checkout of the repository's `CORE/documentary_core`, `CORE/scripts` and `PHASE_C_EXECUTION/PATCHES` tree required by the harness. GitHub source-file retrieval was used for inspection only; it did not create an executable local repository checkout. The earlier 54/54 result therefore remains a local reproduction of bridge behavior, not proof that the official patcher scripts and project validator ran together.

An independent static integrity pass over the structured delivery ZIP confirmed all ten checks: delivery-manifest hash, chapter audio hash, Visual Handoff Index hash, runtime mapping hash, index/mapping scene-ID agreement, scene count agreement, both per-scene spec hashes and both `APPROVED_FOR_PHASE_C` statuses. This is package-integrity evidence only; it does not substitute for the project-owned validator or the exact harness.

A source inspection confirmed a non-blocking importer mismatch:
- External Core v0.1.0 `delivery_importer.py` hardcodes `delivery/VISUAL_HANDOFF_INDEX.json` and expects its legacy `artifacts` array.
- The structured delivery declares the index at `vox_source/plans/VISUAL_HANDOFF_INDEX.json`, using the structured `scenes` schema.
- Therefore the importer warning `VISUAL_HANDOFF_INDEX.json ausente` is expected and does **not** mean the structured sidecar is absent or invalid. The v1.4 bridge receives the validated mapping/spec paths explicitly from the harness. Automatic discovery/consumption of the nested index by the legacy importer remains unimplemented. Do not fix this by merely changing the path: the schemas differ and need an explicit compatibility design if automatic importer support is required.

Rights remain test-only: the fixture has `license_status=TEST_ONLY` and classification `SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE`. The project-owned validator is expected to preserve `rights_clearance_gate_passed=false`; the external Asset Registry's `render_eligible` flag is not a legal-rights decision. No renderer, animation, mux, audiovisual QC, Windows/GPU homologation or production approval was performed.

**Next exact action:** execute this official harness in a real checkout/workspace containing the repository tree plus the three verified ZIPs. Keep the original source archives unchanged and retain `probe_report.json`. Do not promote the integration to production-homologated until that run passes and the separate real-rights/runtime/render gates are completed.


## 11. Renderer compatibility checkpoint — 2026-12-01

The separate Pillow + FFmpeg renderer baseline from `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` was inspected from the pinned master handoff archive. It is not the same package as external Execution Core v0.1.0. Its isolated package suite passed **49/49 tests**. This is unit-test evidence only; no render was run.

The current synthetic Execution Core requirement union was evaluated against the baseline adapter profiles. No profile was compatible:
- `aigeek_ffmpeg`: missing `FEATURE:KEYFRAMES` and `FEATURE:LAYER_KEYFRAMES`;
- `ffmpeg`: missing the full composition/model/layer/keyframe/text requirements;
- `remotion` candidate: missing the synthetic composition label, layer-keyframe capability and model/module tags.

The synthetic composition identifier is not a production composition type, so this outcome must not be generalized to real episodes. Do not add capabilities to adapter profiles without implementation evidence.

The baseline renderer does not consume the new Core's `composition_manifest.json` directly. It expects normalized delivery, timeline, Asset Registry and optional Visual Execution Plan. Its current Pillow layer path does not map the structured sidecar's nested `transform` and per-layer keyframes; its text path does not implement the complete `text_overlays[]` contract. It does have an approved-video animation path, limited camera filters, cuts/fades and source-audio-preserving assembly. Details and source hashes are recorded in `CORE/FASE_C_RENDERER_COMPATIBILITY_GAP_AUDIT_v1.0.0.md`.

**Next technical work:** define and test a fail-closed adapter from the new Execution Core outputs to the existing renderer. Preserve normalized transforms, exact text overlay placement/overflow, timing, approved-video animation and audio immutability. Do not execute a render using the current TEST_ONLY fixture. The official exact-source harness remains separately pending until a reproducible repository checkout is available.


## 12. Renderer Bridge v0.1.0 implementation checkpoint

The initial fail-closed bridge exists at `CORE/documentary_core/adapters/renderer_bridge_v0_1.py`, with 19 repository tests at `CORE/tests/test_renderer_bridge_v0_1.py`. The implementation boundary is recorded in `CORE/FASE_C_RENDERER_BRIDGE_IMPLEMENTATION_v0.1.0.md`; the Phase B/renderer schema gaps are recorded in `CORE/FASE_C_RENDERER_SCHEMA_COMPATIBILITY_AUDIT_v1.0.0.md`.

The public bridge entrypoint accepts a delivery root and invokes project-owned `validate_delivery` internally with synthetic-fixture acceptance disabled; the private mapper receives the validator's `VoxDelivery` result. It checks rights/synthetic status, delivery identity, model lock, Asset Registry approval/hash/rights, scene links and measured audio coverage. It prepares a renderer-facing intermediate only; `render_ready` remains false.

The v0.1.0 mapper accepts only explicit legacy geometry with fit policy, full-frame NORMALIZED 2D, static 2D orthographic identity camera, HOLD/static motion and CUT/NONE. It blocks nested structured transforms/anchors, ambiguous geometry, missing fit policy, time-varying keyframes, positioned `text_overlays[]`, non-opaque alpha, masks, depth, video layers, unsupported constraints, camera movement, 2.5D/3D, perspective and non-normalized coordinate spaces.

Repository Core CI passed on Windows and Ubuntu at commit `6e0e93ba94a4f75e7660d0bbb78f1b2bd0798858` (run `46666018109`); Agent Skills Validation passed at run `46666017786`. The synthetic fixture remains blocked and no render was run. The official exact-source harness remains separately pending.
