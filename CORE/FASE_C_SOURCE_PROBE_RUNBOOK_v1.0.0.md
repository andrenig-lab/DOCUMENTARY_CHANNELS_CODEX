# FASE C Source Probe Runbook — v1.0.0

> **Superseded by v1.1.0.** This document records the legacy-package baseline probe. Use `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md` for the structured-sidecar exact-source probe.

**Purpose:** reproducibly run the exact user-supplied Delivery Preflight v0.2.2 and Execution Core v0.1.0 source packages against an exporter-generated synthetic Vox B→C delivery.  
**Scope:** pre-render compatibility only. The harness never invokes a real renderer.

## 1. Source packages and integrity

Keep the original ZIPs outside the repository. The probe reads them and extracts working copies into a user-selected workspace; it does not edit or copy the original ZIP files into Git.

| Package | Required SHA-256 |
|---|---|
| AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip | cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2 |
| FASE_C_EXECUTION_CORE_v0.1.0.zip | febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3 |

The harness accepts Vox B→C Exporter v1.0.0 and v1.1.0. The current CI synthetic artifact is v1.1.0.

## 2. Delivery ZIP selection

The CI artifact named vox-bc-export-synthetic-Linux is an outer artifact archive containing an inner vox-bc-export-synthetic.zip. Pass the inner ZIP to --delivery-zip, not the outer artifact archive.

The inner package must contain:
- delivery_manifest.json
- handoff_audit.json
- chapter WAV files
- asset files
- planning CSVs

The handoff audit must classify the package as SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE. Real episodes are rejected by this test harness.

## 3. Windows invocation

Prerequisites: Python 3.11+ and FFprobe available on PATH. Use a new, empty workspace directory. The PowerShell wrapper checks both source ZIP hashes and FFprobe availability before calling the Python probe:

    .\CORE\scripts\run_fase_c_source_probe.ps1 -DeliveryZip "D:\TEST_ARTIFACTS\vox-bc-export-synthetic.zip" -PreflightZip "D:\USER_SOURCE_PACKAGES\AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip" -ExecutionCoreZip "D:\USER_SOURCE_PACKAGES\FASE_C_EXECUTION_CORE_v0.1.0.zip" -Workspace "D:\TEST_ARTIFACTS\FASE_C_SOURCE_PROBE_RUN"

Equivalent Python invocation:

    python .\CORE\scripts\verify_vox_export_against_fase_c.py --delivery-zip "D:\TEST_ARTIFACTS\vox-bc-export-synthetic.zip" --preflight-zip "D:\USER_SOURCE_PACKAGES\AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip" --execution-core-zip "D:\USER_SOURCE_PACKAGES\FASE_C_EXECUTION_CORE_v0.1.0.zip" --workspace "D:\TEST_ARTIFACTS\FASE_C_SOURCE_PROBE_RUN"

The workspace must be empty. With --workspace, the probe preserves:
- extracted Preflight source;
- extracted Execution Core source;
- extracted synthetic delivery and its preflight_report.json;
- capability-discovery and composition-validation run folders;
- synthetic_adapter.json;
- probe_report.json.

Without --workspace, the probe uses a temporary directory that is deleted after completion.

## 4. Expected result from the currently inspected synthetic package

Verified on 2026-12-01 with the exact source ZIP hashes above and a v1.1.0 synthetic delivery:
- DOCUMENTARY_CHANNELS-owned B→C importer: accepted only with the explicit test-only override; reports synthetic_test_fixture=true and rights_clearance_gate_passed=false. FFprobe measured the chapter WAV and its duration matched the manifest.
- Standalone Delivery Preflight v0.2.2: passed.
- First Execution Core pass: BLOCKED_ENGINE_CAPABILITY — expected discovery result because no real adapter is supplied.
- Second pass with a no-command synthetic capability declaration: COMPOSITION_PLAN_VALIDATED_NOT_RENDERED.
- Importer: IMPORTED_LEGACY_PREFLIGHT_PASSED.
- Asset Registry: VALIDATED.
- Timeline Builder: BUILT, 1 chapter, 2 scenes, 2 transcript segments, 4.0s measured audio.
- Visual Interpreter: INTERPRETED, with 2 VISUAL_SPEC_MISSING warnings.
- Asset eligibility: ASSETS_ELIGIBLE.
- Synthetic adapter: COMPATIBLE; this is a capability declaration only, not a renderer.
- Composition: COMPOSITION_PLAN_VALIDATED, zero blocking issues, four warnings (NO_EXPLICIT_LAYERS and NO_EXPLICIT_KEYFRAMES for each scene).
- Final state: COMPOSITION_PLAN_VALIDATED_NOT_RENDERED, render_ready=false.

The standalone Preflight also warns that it did not infer the timestamp basis, did not compare actual audio duration against scene times, and did not execute a renderer. The Execution Core Timeline Builder did measure the 4.0s audio and built the timeline.

## 5. Compatibility gaps surfaced by the probe

1. Visual specifications are not yet bound into the external runtime package. The Visual Interpreter reports VISUAL_SPEC_MISSING for both scenes. The package has scene/composition IDs but no resolvable per-scene visual spec path or Visual Handoff Index.
2. Layer/keyframe detail is absent. Composition validation warns NO_EXPLICIT_LAYERS and NO_EXPLICIT_KEYFRAMES for both scenes. This is not a render validation.
3. Rights semantics are too weak in Execution Core v0.1.0. Its Asset Registry checks that license_status is non-empty but does not interpret TEST_ONLY as non-cleared. In the synthetic package, an asset with license_status=TEST_ONLY, approved manifest status and a hash-bound test approval is marked render_eligible=true. This is not legal clearance. The current probe remains safe because the project-owned importer preserves the test-only rights boundary, the external probe uses a no-command adapter and the final result has render_ready=false.
4. The synthetic adapter is not an engine. COMPATIBLE only means its declared capability labels match the requirements. It has no commands and cannot render.
5. No audiovisual output is tested. No animation, composition render, mux, final MP4 or human QC occurs.

Do not patch the user-owned source ZIPs as part of this probe. Port any required policy into DOCUMENTARY_CHANNELS-owned contracts/Core, then rerun compatibility tests.

## 6. Interpretation

A passing probe means the synthetic B→C package can be imported, indexed, timed and composition-planned by the supplied source packages under a test-only capability declaration. It does not mean render-ready, legally cleared, visually complete, Windows/GPU-homologated or production-approved.
