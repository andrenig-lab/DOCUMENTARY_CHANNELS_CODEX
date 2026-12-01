# FASE C Renderer Bridge v0.1.0 — Implementation Status

**Status:** Implemented as an isolated candidate module; local unit tests and repository CI passed on Windows and Ubuntu. **Not production-homologated.**  
**Date:** 2026-12-01  
**Scope:** Narrow fail-closed bridge from the newer Execution Core composition output to the existing Pillow + FFmpeg renderer's optional visual plan input.  
**Authority:** Active Vox B→C v1.1.0 contract remains unchanged. The structured visual sidecar remains additive.

## 1. Implemented files

- \`CORE/documentary_core/adapters/renderer_bridge_v0_1.py\`
- \`CORE/tests/test_renderer_bridge_v0_1.py\`
- Public adapter exports added to \`CORE/documentary_core/adapters/__init__.py\`

The bridge accepts:
1. validated \`composition_manifest\`;
2. built \`timeline\`;
3. validated \`asset_registry\`;
4. the \`VoxDelivery\` object returned by the project-owned \`validate_delivery\` importer.

It can emit a separate renderer-facing \`visual_execution_plan\` intermediate. It does not invoke FFmpeg, modify media, or set \`render_ready=true\`.

## 2. Mandatory gates implemented

- Composition status must be \`COMPOSITION_PLAN_VALIDATED\`; its \`render_ready\` must remain false.
- The rights/provenance input must be a project-owned \`VoxDelivery\` validation result, not an arbitrary caller-supplied boolean.
- Synthetic test fixtures are blocked; the validator's rights gate must pass.
- Validated delivery episode and visual-model identity must match the composition.
- Exactly one supported visual model must be locked across all scenes.
- Timeline scene IDs, chapter IDs, scene timing, and model IDs must match the composition.
- Scene coverage must be contiguous and match each chapter's measured audio duration; gaps, overlaps and duration drift block.
- Asset Registry must be \`VALIDATED\`; every referenced asset must exist, be linked to the scene, be render-eligible, have a verified SHA-256, have content-hash-bound approval, and have a resolved rights status.

The bridge records canonical JSON SHA-256 fingerprints for the composition manifest, timeline and Asset Registry. These are fingerprints of the supplied JSON objects, not substitutes for original archive/media hashes.

## 3. Narrowly supported mapping

The v0.1.0 mapper only passes through legacy layer geometry that already has explicit \`x\`, \`y\`, \`width\` and \`height\`, plus supported legacy presentation fields. It preserves z-order and asset references.

Supported camera families are limited to the renderer's existing static/hold and conservative push/pull/pan family names. Only static/hold motion is accepted. Only CUT/NONE transitions are mapped in this version. A single camera pose, and one static keyframe per distinct target, are not classified as time-varying animation.

A successful result is named \`RENDERER_INPUTS_PREPARED_NOT_RENDERED\`; its \`render_ready\` remains false. It is only an intermediate mapping result, not permission to render.

## 4. Explicitly blocked — no silent degradation

- Structured nested layer \`transform\` / anchor objects: no lossless conversion to the baseline's geometry contract has been implemented.
- Missing/ambiguous layer dimensions or coordinate semantics.
- Time-varying layer or camera keyframes.
- Positioned \`text_overlays[]\` collections, including style, placement and overflow behavior.
- Non-static motion without a separate approved, hash-verified video asset integration.
- Unsupported camera families and transitions beyond CUT/NONE.
- Unresolved rights, synthetic fixtures, approval/hash failures, unknown/unlinked assets, or timing mismatch.

The bridge does not collapse multiple text overlays into the legacy scalar \`onscreen_text\` field. It does not invent geometry from image dimensions, infer anchors, or convert unsupported movement into a static hold.

## 5. Local verification

- Candidate bridge unit tests: **11/11 passed** in the isolated local test harness.
- The actual synthetic Execution Core fixture was passed through the bridge using a synthetic \`VoxDelivery\` validation object: result **BLOCKED**, \`render_ready=false\`, 10 blocking issue instances.
- Distinct blocking categories observed: synthetic fixture, failed rights gate, unresolved TEST_ONLY asset rights, unsupported nested transform, ambiguous geometry, and unsupported positioned text overlays.
- No render, mux, final QC, Windows execution, or GPU/NVENC test was performed.

Repository CI passed on the corrected branch commit `081abeeb70e5a59de41de36d3961e7244926b1d1`: Windows and Ubuntu jobs both succeeded, including unit tests, Asset Intelligence tests, synthetic ZIP artifact upload, wheel build and adapter packaging verification. The run completed successfully as GitHub Actions run `46664058992`. The first CI attempt had one stale test-fixture mutation; it was corrected before the successful run.

## 6. Remaining work before production use

1. Pass repository CI on Windows and Ubuntu.
2. Implement a lossless structured-transform mapper only after coordinate-space, anchor, scale, fit and geometry semantics are bound to the authoritative Phase B schema.
3. Implement full positioned text-overlay rendering with style resolution and no-truncation tests, or keep affected scenes blocked.
4. Integrate approved animation-video selection and verify its content-bound approval and five-second limit.
5. Add source-archive/media hash checks at the bridge boundary and retain pre/post narration hashes.
6. Run the official exact-source pre-render harness in a reproducible repository checkout.
7. Validate against a real approved, rights-cleared episode; then test in the target Windows environment and perform audiovisual QC.

**Decision:** v0.1.0 is an initial fail-closed adapter candidate, not a production renderer integration. Do not run production render through it until all remaining mapping and verification gates are implemented and independently tested.
