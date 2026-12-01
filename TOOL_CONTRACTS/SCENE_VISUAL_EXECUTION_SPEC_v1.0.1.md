# Scene Visual Execution Specifications v1.0.1

**Status:** proposed Phase B structured sidecar contract; design-time only. It does not replace Vox B→C v1.1.0, Preflight v0.2.2 or the Scene Composition schema.

## Purpose

This sidecar closes the gap between preserved visual intent and explicit, engine-neutral execution specifications. It is one episode-level file: `planning/scene_visual_specs.json`. Each record is keyed by the existing `scene_id`; it must not create scenes, assets, timings or editorial claims.

## Authority and no-inference rule

- Phase B authors and approves these structures. Phase C validates and resolves them against installed adapter capabilities.
- The source fields `layer_plan`, `camera_plan`, `transition` and `onscreen_text` remain preserved verbatim under `source_intent`.
- A descriptive sentence, prompt, camera label or parallax note is never converted into layer geometry, camera keyframes, transition parameters or text-overlay placement.
- Missing values are not defaulted. A scene without an explicit camera, layer or an explicit transition/text status is not execution-ready. Every `APPROVED_FOR_PHASE_C` scene must also provide a non-placeholder `composition_type`, explicitly authored by Phase B as the runtime composition family/capability. It must never be inferred from `composition_id`, `visual_model_id`, `visual_method` or descriptive prose.
- All `asset_id` values must resolve through the Asset Registry. File presence, prompt claims and source text do not prove alpha, rights or approval. `SOURCE_ALPHA` is a requested compositing mode, not proof that the bytes contain a valid alpha channel; the runtime must inspect the asset.
- Scene times are chapter-local seconds and must fit the measured chapter WAV duration. Keyframe times are relative to the scene start and must not exceed its duration.
- `z_index` is an explicit compositing order and must be unique across all image layers and text overlays in the scene. Every scene declares one coordinate space inherited by layer transforms and matched by the camera. 2D uses NORMALIZED or CANVAS_PIXELS; 2.5D may use NORMALIZED or WORLD_UNITS; 3D requires WORLD_UNITS. For 2.5D/3D every layer must carry explicit depth and depth_unit. Every layer transform requires explicit position, rotation, scale and anchor.
- Masks must reference a resolvable asset; a layer marked `MASK_ASSET` must include `mask_asset_id`.
- Camera coordinates use the scene's declared coordinate space. The first camera keyframe defines time zero; keyframes must be unique, ascending and within the scene interval. A static camera is represented by one explicit keyframe; a moving camera has authored keyframes. No camera trajectory is inferred from `motion_type`.
- Text must be exact, have a named source/authority and an approved `style_ref`. Placement is normalized to the canvas. Overflow policy is fixed to wrap or block; truncation is prohibited.
- Transitions are attached to the immediately following scene in episode order. `CUT` and `MATCH_CUT` have zero duration; duration-based transitions require positive duration. An `EDITORIAL_WIPE` requires an explicit direction or mask asset.

## Status model

- `DRAFT`: editable, never executable.
- `APPROVED_FOR_PHASE_C`: Phase B has approved the structured specification and supplied a non-empty `spec_approval_ref` pointing to the authoritative approval-log record; still subject to Phase C asset/capability gates.
- `BLOCKED`: unresolved or contradictory specification; downstream execution must stop.

For transitions and text overlays, use `NOT_REQUIRED` only when their absence is an intentional editorial decision. `BLOCKED` is not equivalent to `NOT_REQUIRED`.

## Mapping from existing Phase B source

| Existing source | Sidecar destination | Rule |
|---|---|---|
| `scene_plan_v2.csv:scene_id/chapter_id/start_time_local/end_time_local` | matching scene identity/timing | Exact copy; timing stays chapter-local |
| `scene_plan_v2.csv:layer_plan` when supplied as an extension | `source_intent.layer_plan` | Preserve only; never parse prose into layers |
| `scene_plan_v2.csv:camera_plan` | `source_intent.camera_plan` | Preserve only; camera keyframes are separately authored |
| `scene_plan_v2.csv:transition` | `source_intent.transition` | Preserve only; normalized transition is separately authored |
| `scene_plan_v2.csv:onscreen_text` | `source_intent.onscreen_text` | Preserve exact source; overlay also requires authority, style and placement |
| `animation_plan.csv:camera/parallax/action/prompt` | `source_intent.animation_plan_refs` plus original bridge record | Context only; never converted to keyframes |
| Asset manifest | `layers[].asset_id` / masks | Explicit IDs only; registry resolves path, hash, rights and approvals |

The sidecar envelope copies `episode_id`, `channel_id` and `handoff_id` from the approved A→B handoff; the validator can verify these values with `--handoff`. The current `scene_plan_v2.csv` header does not contain a `layer_plan` column. The bridge may preserve it when present as a documented extension/visual-spec sidecar, but the exporter must not pretend it is a canonical CSV column.

## Validation and acceptance

The companion validator must reject:
- any layer, layer mask or transition mask asset ID absent from the supplied asset manifest when `--asset-manifest` is used;
- duplicate layer z-index values, which would make compositing order ambiguous;
- duplicate scene/layer/overlay IDs;
- any episode/channel/handoff mismatch against the approved A→B envelope when `--handoff` is supplied;
- any missing/extra scene ID or chapter/time/model mismatch against the canonical `scene_plan_v2.csv` when `--scene-plan` is supplied;
- an APPROVED_FOR_PHASE_C spec without `spec_approval_ref`;
- invalid or reversed scene intervals;
- camera or layer keyframes outside the scene interval;
- camera targets or masks referencing unknown layer IDs;
- missing depth for 2.5D/3D layers;
- invalid mask declarations;
- text with missing authority/style/placement or truncation policy;
- transitions with missing target, invalid duration or unsupported parameters;
- scene/episode/channel/handoff drift;
- any scene marked APPROVED_FOR_PHASE_C with unresolved required structures.

Passing this contract means **STRUCTURED_SPEC_VALIDATED_NOT_RENDERED** only. It does not prove that a renderer adapter exists, that media is approved, or that a real video can be rendered.

## Operational compatibility boundary

The Vox B→C v1.1.0 exporter preserves the complete Phase B `planning/` tree under `vox_source/phase_b_planning/`. Therefore this sidecar can travel as source evidence without changing the active delivery contract. The supplied Execution Core v0.1.0 does not consume the Phase B sidecar directly. The repository has a native per-scene runtime-spec adapter and a Visual Handoff Index in the Vox exporter; `scripts/export_phase_b_with_visual_specs.py` is the candidate orchestration path that joins them. That combined path remains pending repository test execution and an exact-source probe. Do not set `render_ready=true` or claim animation support from sidecar validation alone.

This sidecar is an additive specification path. It is not yet mandatory for legacy Vox B→C v1.1.0 packages. For episodes opting into structured visual execution, every scene must have an approved record before the relevant adapter is allowed to execute it.

## Validator usage

Run the structural validator alone, or supply the original sources for cross-checking:

```powershell
python scripts/validate_scene_visual_specs.py planning/scene_visual_specs.json --scene-plan planning/scene_plan_v2.csv --asset-manifest planning/asset_manifest.csv --handoff handoff/a_to_b_handoff.json
```

The validator reports `STRUCTURED_SPEC_VALIDATED_NOT_RENDERED`; that result is not renderer or production approval.

## Files

- Schema: `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json`
- Template: `PHASE_B/VISUAL_PLANNING_V2/scene_visual_specs_template.v1.0.1.json`
- Mapping: `TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_VISUAL_SPECS_MAPPING_v1.0.0.csv`
- Validator: `scripts/validate_scene_visual_specs.py`
