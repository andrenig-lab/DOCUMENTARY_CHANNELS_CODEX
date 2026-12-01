# FASE C Execution Core Gap Reconciliation — v1.7.0

**Date:** 2026-12-01  
**Status:** Current technical checkpoint; pre-render integration remains incomplete.  
**Supersedes:** v1.6.0 for current status.  
**Authority:** First conversation and `DECISIONS/PROJECT_DECISION_LEDGER.md`.  
**Active delivery contract:** Vox B→C v1.1.0. Structured visual sidecar remains additive/optional. User-owned ZIPs remain unchanged.

## 1. Executive status

| Area | Current evidence | Status |
|---|---|---|
| Project-owned B→C exporter, index and structured mapping | Core Tests #790 passed 153/153 Windows and Ubuntu; structured CI artifact inspected | IMPLEMENTED / TESTED-SYNTHETIC |
| Preflight v0.2.2 | Exact ZIP present; tests 6/6 passed; accepted the structured synthetic package | LOCAL SOURCE-VERIFIED |
| Execution Core v0.1.0 pristine | Exact ZIP hash pinned; pristine tests 44/44 passed | LOCAL SOURCE-VERIFIED |
| v1.3/v1.4 bridge behavior | Local reproduction tests 54/54 passed; both scenes' structured fields preserved | TESTED-SYNTHETIC / REPRODUCED |
| Official combined source harness | Script, project validator and official patchers source-reviewed; harness itself not run | PENDING |
| Structured package integrity | Ten static hash/identity/scene/spec checks passed | STATICALLY VERIFIED |
| Existing Pillow + FFmpeg renderer baseline | Separate v1.0.2 package unit tests 49/49 passed | LOCAL UNIT-TESTED |
| New Core → renderer adapter | No adapter exists; explicit schema gaps documented | NOT IMPLEMENTED |
| Real render, mux and audiovisual QC | Not run | PENDING |
| Target Windows/GPU homologation | Not run | PENDING |
| Rights clearance for synthetic fixture | `TEST_ONLY`; project-owned gate remains false | NOT CLEARED |

Do not combine these rows into a general “pipeline passed” claim. Each result has a separate scope.

## 2. Exact source inputs and integrity

All three inputs are present in the active working session and match their pinned SHA-256 values:

- Preflight v0.2.2: `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2`.
- Execution Core v0.1.0: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.
- Structured B→C synthetic delivery: `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`.

The earlier statement that the Preflight ZIP was unavailable is superseded. Do not ask the user to reattach it.

The structured delivery's static audit passed ten checks covering delivery manifest, chapter audio, Visual Handoff Index, mapping, scene IDs/count, both scene-spec hashes and both approved spec states. This does not substitute for the project-owned validator or the combined harness.

## 3. What has actually run

### 3.1 Preflight

- Preflight v0.2.2 tests: **6/6 passed**.
- Exact Preflight accepted the structured synthetic delivery with one chapter, two scenes, one asset and two transcript segments.
- Audio and asset hashes matched.
- Source files were not modified.

### 3.2 Execution Core and bridge reproduction

- Pristine Execution Core v0.1.0 tests: **44/44 passed**.
- After local reproductions of v1.3 Visual Intent and v1.4 Structured Visual Specs bridge behavior: **54/54 passed**.
- The isolated patched copy reached `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`.
- Both scenes retained authored layer/keyframe data, one text overlay each and the structured visual sidecar status.
- The adapter was a no-command synthetic capability declaration, not a renderer.

**Critical boundary:** the 54/54 suite used locally reproduced bridge logic. It did not execute the official repository patcher scripts verbatim.

### 3.3 Project-owned validator and official harness

The official harness is `CORE/scripts/verify_vox_export_against_fase_c.py`. It:
1. validates delivery and structured index/mapping/spec integrity;
2. invokes the project-owned Vox B→C validator with explicit synthetic-fixture allowance;
3. asserts `synthetic_test_fixture=true` and `rights_clearance_gate_passed=false`;
4. runs the exact Preflight;
5. applies the official v1.3 and v1.4 patchers to an extracted, hash-verified Execution Core copy;
6. runs that copy's full TESTS suite;
7. invokes the runtime with explicit mapping/spec paths and a no-command capability declaration;
8. stops at composition validation.

The exact script, validator and patchers were fetched and source-reviewed. The official combined harness has **not** run. The active local runtime contains the ZIPs and isolated package copies but no executable checkout of the repository's `CORE/`, `PHASE_C_EXECUTION/PATCHES/` and associated package tree. A direct Git clone was attempted but the runtime could not resolve GitHub; no source ZIP or project file was modified.

Do not claim the official harness passed. The next time a reproducible checkout is available, run the official script and retain its `probe_report.json`.

## 4. Importer/index compatibility note

The external Execution Core v0.1.0 `delivery_importer.py` contains a legacy root-level index lookup and expects its older `artifacts` structure. The current structured package declares its index under `vox_source/plans/VISUAL_HANDOFF_INDEX.json` and uses a `scenes` structure.

This warning is not evidence that the structured package is missing or invalid:
- the project-owned B→C validator resolves the manifest-declared index path and validates the structured `scenes` schema;
- the official combined harness validates the mapping/specs and passes their paths explicitly to the v1.4 bridge;
- automatic discovery of the nested structured index by the legacy external importer remains unsupported.

Do not fix this by changing only the path. Any future automatic-importer support must explicitly translate/validate the schema difference. It is not required for the current explicit mapping path.

## 5. Rights boundary

The fixture is classified `SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE` and uses `license_status=TEST_ONLY`.

- Project-owned rights gate must remain `rights_clearance_gate_passed=false`.
- The external Asset Registry's `render_eligible` flag is not legal clearance.
- Synthetic hash-bound fixture approval is not a real asset rights/attribution approval.
- No render may be described as production-approved on the basis of this fixture.

## 6. Existing renderer baseline — separate package

The master handoff archive contains the separate `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` Pillow + FFmpeg renderer baseline. It is not the same source package as external Execution Core v0.1.0.

Evidence:
- Pinned master handoff archive SHA-256: `84dce03aeeca10b5dff10fb4419d06f3cb832a7b7b14b1cb9c8d5ca5b5329699`.
- `render_engine.py` v1.0.0 SHA-256: `5e2024a0573a2ff5440e2509d6421fe3f07c3480d1f90cd46466e7dca4b36bb5`.
- `engine_adapters.py` v0.2.0 SHA-256: `88d6c6b9a66b497bc804e4c6d5f4ba07ca6240d59127cd48c246db2aee6bedeb`.
- Isolated baseline test suite: **49/49 passed**.

The baseline renderer accepts normalized delivery, timeline, Asset Registry and optional Visual Execution Plan. It does not consume the new Composition Manifest directly. Its Pillow layer path does not interpret the structured sidecar's nested transform/per-layer keyframe contract. Its text path does not implement the full positioned `text_overlays[]` contract. It supports limited camera filters, cuts/fades and explicitly approved video animation assets; the existing five-second generative segment limit remains applicable.

A capability check against the current synthetic requirement union selected no real adapter:
- `aigeek_ffmpeg` lacked `FEATURE:KEYFRAMES` and `FEATURE:LAYER_KEYFRAMES`;
- basic FFmpeg lacked the composition/model/layer/text feature set;
- the Remotion candidate lacked the synthetic composition label, layer-keyframe capability and model/module tags.

This is specific to the synthetic fixture; `COMPOSITION:SYNTHETIC_TEST_COMPOSITION` is not a production composition type. Do not generalize the no-selection result to real episodes or inflate adapter capabilities to make the test pass.

Full details: `CORE/FASE_C_RENDERER_COMPATIBILITY_GAP_AUDIT_v1.0.0.md`.

## 7. Next technical milestone: Renderer Adapter

A proposed contract now exists at `CORE/FASE_C_RENDERER_ADAPTER_CONTRACT_v0.1.0.md`. It is PROPOSED only, not implemented or production-approved.

The adapter must:
- read the new Core's timeline, Asset Registry, Visual Execution Plan and Composition Manifest;
- enforce project-owned rights, approval, hashes, model lock and measured audio coverage;
- map only explicit, unambiguous static transforms and text overlay layout;
- distinguish a static single-pose transform from real time-varying keyframe animation;
- block unsupported keyframes, camera curves, transitions, text overflow and spatial modes;
- preserve approved-video animation and the five-second generative limit;
- leave source narration/assets unchanged and record before/after hashes;
- add integration tests before enabling rendering.

Do not assume Remotion or Blender is the default. Do not change the active renderer baseline or the external Execution Core source package without an isolated compatibility implementation and regression tests.

## 8. Remaining gates

1. Obtain a reproducible local checkout of the current repository branch and run the official exact-source harness.
2. Implement and test the proposed renderer adapter in an isolated branch/module.
3. Use synthetic data only for mapping/unit tests; no synthetic TEST_ONLY production render.
4. Validate the adapter with a real approved episode and rights-cleared assets.
5. Perform target-Windows runtime and GPU/encoder verification.
6. Render, mux and conduct human audiovisual QC against the immutable approved narration and Phase B plan.

The project remains within FASE A/B/C. No FASE D is introduced. PR #5 remains open, Draft and unmerged; do not merge or start Codex without explicit authorization.


## 9. Renderer Bridge v0.1.0 — implemented candidate, not homologated

The bridge and its 19 repository tests are at `CORE/documentary_core/adapters/renderer_bridge_v0_1.py` and `CORE/tests/test_renderer_bridge_v0_1.py`. The Phase B v1.0.1 schema-to-renderer limitations are documented in `CORE/FASE_C_RENDERER_SCHEMA_COMPATIBILITY_AUDIT_v1.0.0.md`.

The public bridge entrypoint accepts a delivery root and invokes project-owned `validate_delivery` internally with synthetic-fixture acceptance disabled. The private mapper checks rights/synthetic status, delivery identity, model lock, Asset Registry approval/hash/rights, asset links and measured audio coverage, and emits only a renderer-facing intermediate with `render_ready=false`.

The v0.1.0 mapper accepts only explicit legacy `x/y/width/height` geometry with fit policy, full-frame NORMALIZED 2D, static 2D orthographic identity camera, HOLD/static motion and CUT/NONE. Structured transforms/anchors, ambiguous geometry, missing fit policy, time-varying keyframes, positioned text overlay arrays, non-opaque alpha, masks, depth, video layers, unsupported constraints, moving camera families and unsupported spatial/transition modes remain blocked.

Repository Core CI passed on Windows and Ubuntu at commit `408ebda0336fef31afdf13bf2e09550b9dfa4eab` (run `46665635875`); Agent Skills Validation passed (run `46665649126`). The synthetic fixture remains blocked. No render was run. The official exact-source harness, real rights-cleared episode validation and target-Windows renderer execution/QC remain open.

The missing fit policy and incomplete transform/anchor pivot semantics are blockers, not permission to infer renderer defaults.
