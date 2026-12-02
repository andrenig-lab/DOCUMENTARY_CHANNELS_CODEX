# FASE C Renderer Compatibility Gap Audit v1.0.0

**Date:** 2026-12-01  
**Status:** Source inspection and isolated unit-test verification complete; no render executed.  
**Scope:** Compare the structured FASE C output from the pinned Execution Core v0.1.0 probe with the existing Pillow + FFmpeg renderer baseline.  
**Authority:** Project Decision Ledger and the approved A/B/C ownership model. This audit does not replace or amend the active B→C v1.1.0 contract.

## 1. Sources and identity

The existing renderer baseline is contained in the master handoff archive under:

`02_ACTIVE_SOURCE/DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2/DOCUMENTARY_PRODUCTION_SYSTEM/CORE/`

It is **not** the same package as the separately supplied `FASE_C_EXECUTION_CORE_v0.1.0.zip`. Keep the two identities separate.

| Source | SHA-256 |
|---|---|
| `AI_GEEK_PYTHON_REA_MASTER_HANDOFF_2026-11-30.zip` | `84dce03aeeca10b5dff10fb4419d06f3cb832a7b7b14b1cb9c8d5ca5b5329699` |
| Baseline `CORE/render_engine.py` (v1.0.0) | `5e2024a0573a2ff5440e2509d6421fe3f07c3480d1f90cd46466e7dca4b36bb5` |
| Baseline `CORE/engine_adapters.py` (v0.2.0) | `88d6c6b9a66b497bc804e4c6d5f4ba07ca6240d59127cd48c246db2aee6bedeb` |
| Baseline `CORE/composition_engine.py` | `b66fb8f4613f68a8917100b81931a8fb550704c7bef22440b30af08e93e2261e` |

The baseline renderer is a project-owned Pillow + FFmpeg compositor. It supports the five Global Dossiers model identifiers through model-specific palettes and preserves supplied Phase B artwork. It is not a full NLE, a universal 2D rig, a true-3D compositor or a generative-video service.

## 2. Focused test result

The isolated `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` package test suite was executed from its extracted working copy:

- **49/49 tests passed**.
- Coverage includes all five model identifiers, explicit layer composition, preservation of a single approved artwork asset, static-camera behavior, composition/asset/timeline/adapter gates and related failure cases.
- These are package unit tests. They do not prove compatibility with the new structured-sidecar package, a real render, target-Windows behavior or GPU/NVENC operation.

No source ZIP was modified. No render was run.

## 3. Current structured fixture's engine requirements

The patched Execution Core v0.1.0 composition-validation output for the synthetic two-scene fixture declared this episode-wide union:

- `COMPOSITION:SYNTHETIC_TEST_COMPOSITION`
- `FEATURE:KEYFRAMES`
- `FEATURE:LAYERS`
- `FEATURE:LAYER_KEYFRAMES`
- `FEATURE:TEXT_OVERLAYS`
- `MODEL:MIXED_MEDIA_MOTION_GRAPHICS`
- `MODULE:FLAT_VECTOR_2D`

The fixture has one layer per scene, one keyframe per layer at time zero, one camera keyframe at time zero and one text overlay per scene. The animation intent is synthetic and marked pending review; it is not an approved animation instruction or an executable animation.

The baseline adapter was evaluated against this exact requirement file:

| Adapter profile | Available in this analysis environment | Compatible with this synthetic requirement union | Missing capabilities |
|---|---:|---:|---|
| `aigeek_ffmpeg` | Yes | No | `FEATURE:KEYFRAMES`, `FEATURE:LAYER_KEYFRAMES` |
| `ffmpeg` | Yes | No | synthetic composition ID, model/module tags, layers, keyframes and text overlays |
| `remotion` candidate profile | Yes | No | synthetic composition ID, layer keyframes, model/module tags |

The report correctly selected no adapter. This result is specific to the synthetic fixture's exact capability labels. In particular, `COMPOSITION:SYNTHETIC_TEST_COMPOSITION` is a test-only identifier and must not be treated as a real production composition type. Do not infer from this one fixture that no renderer can serve a real episode.

The baseline `aigeek_ffmpeg` profile deliberately does not claim executable layer-keyframe animation. Its documented path for motion beyond supported camera moves is an explicitly approved video asset. Do not add missing capabilities to a profile merely to make the gate pass.

## 4. Concrete integration gaps

### 4.1 Input contract mismatch

The baseline renderer accepts:
- normalized delivery directory with `delivery_manifest.json`;
- `timeline.json`;
- `asset_registry.json`;
- optional `visual_execution_plan.json`.

The newer Execution Core emits a `composition_manifest.json` in addition to timeline, asset registry and visual execution plan. The renderer does not consume the composition manifest directly. A deliberate adapter/mapping layer is required; pointing the renderer at the new manifest is not sufficient.

### 4.2 Layer transforms

The Pillow compositor handles static image and basic shape layers. It reads fields such as `x/y/width/height`, `position`, `size`, `scale`, `opacity` and `rotation`.

The structured sidecar uses a nested `transform` object containing position, rotation, scale and anchor, and can carry per-layer keyframes. The current Pillow compositor does not interpret that nested transform contract or execute per-layer keyframes. Passing the structured layer object through unchanged would therefore risk silently ignoring authored placement and motion.

### 4.3 Text overlays

The structured sidecar carries a `text_overlays[]` collection with exact text, normalized placement, z-index, alignment, style reference and overflow policy.

The baseline renderer's current path uses a single `onscreen_text` / legacy text field and its general text drawing routine. It does not implement the full `text_overlays[]` placement/style/overflow contract. This must be mapped and tested explicitly; otherwise text may be misplaced, collapsed or omitted.

### 4.4 Camera, transitions and animation

- The baseline supports a conservative set of camera-family filters through FFmpeg. It does not execute arbitrary camera keyframe curves.
- It supports clean cuts and explicit fades; unsupported transitions are reported rather than silently fabricated.
- An approved video asset can be selected by the scene's approved animation-plan entry. Generative animation is limited to five seconds by the existing policy; alpha video can be overlaid on a still.
- Text prompts and preserved animation intent are not renderer commands. The current synthetic fixture's pending animation intent must not be treated as approval or executed.

### 4.5 Audio

The baseline renderer measures chapter audio, checks visual coverage against measured duration, concatenates chapter audio in manifest order, leaves source chapter files untouched, and muxes the final audio stream. This is an existing invariant to preserve in any adapter. It does not authorize trimming, speeding up, stretching or reordering narration.

## 5. What is actually resolved

- The structured delivery's index/spec/mapping hashes and scene correspondence passed the static integrity audit recorded in the source-probe runbook.
- The Preflight v0.2.2 tests passed 6/6.
- The isolated bridge-reproduction Execution Core suite passed 54/54, and its composition stage preserved the structured sidecar data for both scenes.
- The separate existing Pillow + FFmpeg baseline package passed 49/49 unit tests.
- The official combined exact-source harness remains unexecuted because the active local runtime lacks an executable checkout of the repository source tree. The 54/54 result is still a local bridge reproduction, not the official patcher run.
- The renderer-to-new-Core integration is not implemented or proven.

## 6. Next technical milestone — Renderer Adapter Contract

The next implementation task is a narrow adapter between the new FASE C output and the existing Pillow + FFmpeg renderer. It should:

1. Read the new Core's validated timeline, Asset Registry and Visual Execution Plan/Composition Manifest.
2. Verify scene/asset IDs, measured chapter timing, model lock, asset approval/hash state and rights gate before creating renderer inputs.
3. Convert normalized nested transforms to the baseline renderer's explicit layer geometry without losing anchor, scale, rotation, z-order or fit behavior.
4. Define a first-class mapping for every `text_overlays[]` item, preserving exact text, normalized placement, style reference, alignment, z-order and no-truncation policy.
5. Distinguish static single-pose transforms from actual time-varying keyframe animation. Do not require a keyframe-animation engine for a static pose; require it when multiple time-separated keyframes or other authored animation genuinely need execution. This distinction must be validated against the Phase B schema and not inferred by dropping fields.
6. Preserve the approved-video animation path and its five-second generative limit; never convert prompt text into executable motion.
7. Preserve the source audio byte-for-byte and adapt visual scene durations to measured narration.
8. Fail closed when a structured feature cannot be represented; do not silently approximate a composition or discard a text overlay.
9. Add integration tests that prove the mapping and blocking behavior before any production render is enabled.

The current fixture is synthetic and has `TEST_ONLY` rights. It is suitable for mapping/unit tests only. It is not a basis for a production render or rights clearance.

## 7. Explicit non-goals

- Do not replace the active Pillow + FFmpeg baseline with Remotion by assumption.
- Do not mark the Remotion profile as compatible without a concrete Remotion project, tested components and a render-level capability test.
- Do not claim true 3D, universal parallax, vector-rig animation or generative I2V support.
- Do not patch the user-supplied Execution Core ZIP or install anything on the user's Windows machine.
- Do not merge PR #5 or promote the optional structured sidecar into a mandatory replacement for B→C v1.1.0.
- Do not run a production render with the synthetic fixture.

**Acceptance boundary:** the next milestone is complete only when the official exact-source pre-render harness passes in a reproducible repository checkout and a tested renderer adapter maps an approved, rights-cleared real episode into the existing renderer without loss of authored visual instructions. Target-Windows/GPU render validation and audiovisual QC remain separate gates.
