# FASE C Renderer Bridge v0.1.0 — Implementation Status

**Status:** Implemented as an isolated candidate module; local unit tests and repository CI passed on Windows and Ubuntu. **Not production-homologated.**  
**Date:** 2026-12-01  
**Scope:** Narrow fail-closed bridge from the newer Execution Core composition output to the existing Pillow + FFmpeg renderer's optional visual plan input.  
**Authority:** Active Vox B→C v1.1.0 contract remains unchanged. The structured visual sidecar remains additive.

## 1. Implemented files

- `CORE/documentary_core/adapters/renderer_bridge_v0_1.py`
- `CORE/tests/test_renderer_bridge_v0_1.py`
- Public adapter exports added to `CORE/documentary_core/adapters/__init__.py`

The bridge accepts:
1. validated `composition_manifest`;
2. built `timeline`;
3. validated `asset_registry`;
4. the delivery root path; the public bridge entrypoint calls project-owned `validate_delivery` itself with `allow_synthetic_test_fixture=False`.

It can emit a separate renderer-facing `visual_execution_plan` intermediate. It does not invoke FFmpeg, modify media, or set `render_ready=true`.

## 2. Mandatory gates implemented

- Composition status must be `COMPOSITION_PLAN_VALIDATED`; its `render_ready` must remain false.
- The public entrypoint accepts a delivery root and invokes project-owned `validate_delivery` itself with synthetic-fixture acceptance disabled; the private mapper receives the validator's `VoxDelivery` result.
- Synthetic test fixtures are blocked; the validator's rights gate must pass.
- Validated delivery episode and visual-model identity must match the composition.
- Exactly one supported visual model must be locked across all scenes.
- Timeline scene IDs, chapter IDs, scene timing, and model IDs must match the composition.
- Scene coverage must be contiguous and match each chapter's measured audio duration; gaps, overlaps and duration drift block.
- Asset Registry must be `VALIDATED`; every referenced asset must exist, be linked to the scene, be render-eligible, have a verified SHA-256, have content-hash-bound approval, and have a resolved rights status.

The bridge records canonical JSON SHA-256 fingerprints for the composition manifest, timeline and Asset Registry. These are fingerprints of the supplied JSON objects, not substitutes for original archive/media hashes.

## 3. Narrowly supported mapping

The v0.1.0 mapper only passes through legacy layer geometry that already has explicit `x`, `y`, `width` and `height`, plus an explicit fit policy and supported legacy presentation fields. It preserves z-order and asset references.

Only a full-frame NORMALIZED 2D scene with a static 2D orthographic identity camera is accepted. Only HOLD/static motion and CUT/NONE transitions are mapped. A single time-zero pose per target is not classified as time-varying animation.

The mapper blocks unspecified fit policy, non-opaque alpha modes, masks, depth, video layers, unimplemented constraints, camera movement families, 2.5D/3D, WORLD_UNITS, perspective and CANVAS_PIXELS. This is intentionally narrower than the baseline renderer's general media capabilities because Phase B intent must be mapped without inference.

A successful result is named `RENDERER_INPUTS_PREPARED_NOT_RENDERED`; its `render_ready` remains false. It is only an intermediate mapping result, not permission to render.

## 4. Explicitly blocked — no silent degradation

- Structured nested layer `transform` / anchor objects: no lossless conversion to the baseline geometry contract has been implemented.
- Missing/ambiguous layer dimensions, normalized bounds or fit policy.
- Time-varying layer or camera keyframes.
- Positioned `text_overlays[]` collections, including style, placement and overflow behavior.
- SOURCE_ALPHA, MASK_ASSET, depth maps, occlusion, parallax, 2.5D/3D and perspective.
- Video layers without an explicit approved-video layer adapter.
- Non-static motion without a separately approved, hash-verified video asset integration.
- Unsupported camera families and transitions beyond CUT/NONE.
- Unresolved rights, synthetic fixtures, approval/hash failures, unknown/unlinked assets, or timing mismatch.

The bridge does not collapse multiple text overlays into the legacy scalar `onscreen_text` field. It does not invent geometry from image dimensions, infer anchors, select a default fit policy, or convert unsupported movement into a static hold.

## 5. Verification

- Initial isolated candidate tests: **11/11 passed**.
- Repository bridge suite expanded to **19 tests**.
- Repository Core CI passed on Windows and Ubuntu at commit `6e0e93ba94a4f75e7660d0bbb78f1b2bd0798858` (run `46666018109`), including unit tests, Asset Intelligence tests, synthetic artifact upload, wheel build and adapter packaging verification.
- Agent Skills Validation passed at run `46666017786`.
- The synthetic Execution Core fixture was previously passed through the bridge using a synthetic `VoxDelivery` validation object: result **BLOCKED**, `render_ready=false`. The later guards add further explicit blockers for unsupported spatial/camera/alpha/depth/video/constraint semantics and missing fit policy.
- No render, mux, final QC, target-Windows renderer execution, or GPU/NVENC test was performed.

## 6. Schema compatibility finding

`CORE/FASE_C_RENDERER_SCHEMA_COMPATIBILITY_AUDIT_v1.0.0.md` records the exact Phase B v1.0.1 contract gaps. The schema has optional normalized `bounds`, but does not fully define the operational `position`/`anchor` pivot relationship and has no layer fit field. The legacy renderer has a fit default, while the Phase B contract prohibits silent defaults. Do not relax the transform blocker until those semantics are authoritative.

## 7. Remaining work before production use

1. Resolve the Phase B transform/pivot and fit-policy contract without changing approved visual intent.
2. Implement full positioned text-overlay rendering with style resolution and no-truncation tests, or keep affected scenes blocked.
3. Integrate approved animation-video selection and verify its content-bound approval and five-second limit.
4. Add source-archive/media hash checks at the bridge boundary and retain pre/post narration hashes.
5. Run the official exact-source pre-render harness in a reproducible repository checkout.
6. Validate against a real approved, rights-cleared episode; then test in the target Windows environment and perform audiovisual QC.

**Decision:** v0.1.0 is an initial fail-closed adapter candidate, not a production renderer integration. Do not run production render through it until all remaining mapping and verification gates are implemented and independently tested.
