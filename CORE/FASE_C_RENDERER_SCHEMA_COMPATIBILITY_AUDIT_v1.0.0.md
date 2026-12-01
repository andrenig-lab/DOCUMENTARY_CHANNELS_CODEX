# FASE C — Phase B Visual Schema to Renderer Compatibility Audit v1.0.0

**Date:** 2026-12-01  
**Status:** Source-level audit; no Phase B schema change proposed or applied.  
**Related implementation:** `CORE/documentary_core/adapters/renderer_bridge_v0_1.py`  
**Authority:** Phase B v1.0.1 schema and execution specification remain authoritative. FASE C must not fill missing values or reinterpret descriptive intent.

## 1. Sources inspected

- `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json`
- `PHASE_B/VISUAL_PLANNING_V2/scene_visual_specs_template.v1.0.1.json`
- `TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.1.md`
- `TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_VISUAL_SPECS_MAPPING_v1.0.0.csv`
- `CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md`
- Existing Pillow/FFmpeg renderer baseline `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` from the supplied master handoff package; its isolated unit suite previously passed 49/49.

## 2. Structured layer contract

The v1.0.1 schema requires each layer to carry `layer_id`, `asset_id`, `role`, `z_index`, `source_type`, `transform` and `alpha_mode`.

The transform requires:
- `position`: vec3;
- `rotation_degrees`: vec3;
- `scale`: vec3;
- `anchor`: vec2.

The optional `bounds` field is a normalized canvas rectangle (`x`, `y`, `width`, `height`). The scene-level coordinate-space declaration is inherited by layer transforms; bounds remain normalized canvas rectangles.

**Unresolved mapping detail:** the schema and execution-spec prose inspected here do not fully define the operational pivot/origin semantics of `position` relative to `anchor`, nor how `bounds` composes with the transform. Do not calculate a renderer top-left rectangle from these fields until that relationship is explicit.

**Fit-policy gap:** the structured layer schema has no `fit` field. The legacy Pillow renderer has a fit behavior (including a default), but the Phase B contract says missing values are not defaulted. The bridge must not silently select `contain`, `cover` or another fit policy. This requires either an authoritative Phase B contract amendment or an explicitly approved fixed renderer policy.

## 3. Spatial and camera modes

The schema allows:
- `spatial_mode`: 2D, 2.5D or 3D;
- `coordinate_space`: NORMALIZED, CANVAS_PIXELS or WORLD_UNITS;
- camera projection: 2D_ORTHOGRAPHIC, 3D_ORTHOGRAPHIC or PERSPECTIVE;
- camera keyframes with position, rotation, zoom and interpolation/easing.

The legacy renderer baseline is a 2D Pillow compositor with conservative FFmpeg camera-family filters. It does not execute arbitrary camera keyframe curves, world-unit transforms, 3D geometry, perspective projection, depth ordering in 3D, occlusion or true parallax. These modes must remain blocked unless a renderer with demonstrated support is selected and tested.

A static camera is explicitly represented by one time-zero keyframe in the Phase B contract. That is not equivalent to multi-keyframe animation. A future mapper may support a static 2D orthographic camera only after checking projection, coordinate space, frame and time-zero pose explicitly.

## 4. Alpha, masks, depth and source types

The schema distinguishes `SOURCE_ALPHA`, `OPAQUE` and `MASK_ASSET`, and supports mask references, depth and depth units. It also distinguishes GENERATED, ARCHIVAL, USER_SUPPLIED, PROGRAMMATIC, RECONSTRUCTION and VIDEO source types.

The Asset Registry's file/hash validation does not prove that an image contains a valid alpha channel or that a mask/depth asset is semantically usable. The legacy compositor's ability to load RGBA pixels is not proof that the Phase B `alpha_mode` contract has been satisfied.

Current safe boundary:
- OPAQUE image layers may be candidates for a future 2D mapping after geometry and fit policy are resolved.
- SOURCE_ALPHA requires byte-level alpha inspection and a verified renderer test.
- MASK_ASSET, depth maps, 2.5D/3D depth, occlusion and parallax remain blocked.
- VIDEO layer source types require explicit video-layer support and content-bound approval; do not assume the renderer's separate scene-animation path handles them.

## 5. Text overlay contract

Each structured overlay requires exact text, language, source/authority, approved `style_ref`, normalized placement rectangle, z-index, alignment and `WRAP_OR_BLOCK_NO_TRUNCATION` overflow behavior.

The legacy renderer's scalar `onscreen_text` path is not equivalent. It does not implement a style registry resolver, per-overlay layout, independent placement, z-order across multiple overlays, line wrapping, max-lines behavior or no-truncation blocking.

Therefore v0.1.0 correctly blocks `text_overlays[]`; it must not flatten these records into one scalar string. A future implementation needs:
1. an authoritative style registry and resolver;
2. font availability and metrics checks;
3. normalized placement to output-pixel conversion;
4. wrapping and max-lines layout;
5. a hard overflow error (never truncation);
6. per-overlay z-order and compositing;
7. tests for long text, Unicode, multiple overlays, boundaries and safe areas.

## 6. Transitions and composition capability

Phase B transition types include CUT, MATCH_CUT, DISSOLVE, EDITORIAL_WIPE and CONTINUITY, with explicit duration/direction/mask semantics. The v0.1.0 bridge maps only CUT/NONE. Other types remain blocked until transition timing, direction, masks and renderer behavior are implemented and tested.

The Phase B `composition_type` is an explicit authored runtime family/capability, not an identifier to infer from prose. The current legacy compositor primarily consumes layers and does not provide a complete registry proving every Phase B composition type. A future bridge must validate composition capability against an explicit renderer capability registry; unknown composition types must block.

## 7. v0.1.0 bridge boundary

The bridge:
- accepts a delivery root in its public entrypoint and invokes project-owned `validate_delivery` internally with synthetic-fixture acceptance disabled;
- passes the returned `VoxDelivery` object to the private mapper;
- checks rights/synthetic classification, episode/model identity, scene timing and measured audio coverage;
- checks Asset Registry eligibility, content-hash-bound approval, rights status and scene links;
- maps only already-explicit legacy `x/y/width/height` layer records;
- limits camera/motion/transition families;
- blocks nested transforms, ambiguous geometry, text overlay arrays and unsupported motion;
- emits an intermediate renderer visual plan only, with `render_ready=false`.

It does not execute a renderer or claim production readiness. The bridge-specific repository suite contains 19 tests; Core CI passed Windows and Ubuntu (run 46666018109), and Agent Skills Validation passed (run 46666017786). The synthetic Core fixture was blocked and was not rendered.

## 8. Next implementation sequence

1. Keep v0.1.0 fail-closed; do not relax transform or text blockers by assumption.
2. Add explicit bridge diagnostics for every structured field that would otherwise be dropped (alpha mode, masks, depth, source type, constraints, spatial mode and projection).
3. Decide whether fit policy belongs in a Phase B schema revision or in a separately approved fixed renderer contract. No decision is assumed here.
4. Define and test an exact identity-transform + normalized-bounds mapping only after pivot/anchor and fit semantics are authoritative.
5. Implement text overlays as a renderer feature, not a string adapter.
6. Add a renderer capability registry for composition types, camera, transition, alpha, mask, depth and animation support.
7. Run the official exact-source pre-render harness, then validate with a real approved, rights-cleared episode.
8. Only after that, perform target-Windows execution, render/mux tests and human audiovisual QC.

No Phase B schema, approved episode, original ZIP or Windows installation was modified by this audit.
