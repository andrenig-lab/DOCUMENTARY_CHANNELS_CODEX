# Structured Scene Visual Specs → FASE C Runtime Adapter v1.0.0

**Status:** additive adapter for the native FASE C Execution Core v0.1.0 visual-spec loader.  
**Source package SHA-256:** febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3.  
**Active delivery contract:** Vox B→C v1.1.0 remains unchanged.  
**Execution status:** runtime spec preparation and interpretation only; no renderer or final QC approval.

## 1. Source finding

The original Visual Interpreter v0.1.0 already supports visual_specs_dir, per-scene composition_spec_path / visual_spec_path, and native root fields for layers, camera, motion, transition and keyframes. The new Phase B sidecar is translated into that existing format; no parallel interpreter is created.

## 2. Components

- Adapter: CORE/documentary_core/adapters/scene_visual_specs_v1_0.py
- Preparation CLI: scripts/prepare_runtime_visual_specs.py
- Validator: scripts/validate_scene_visual_specs.py
- Sidecar schema: TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.0.schema.json
- Runtime patcher: PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py

## 3. Translation contract

For each approved scene, the adapter writes visual_specs/SCENE_ID.json and a scene-to-file mapping. The input sidecar uses schema v1.0.1; every APPROVED_FOR_PHASE_C scene must carry a non-placeholder composition_type selected explicitly by Phase B.

| Phase B source | Native FASE C visual spec |
|---|---|
| layers[] | layers[], preserving authored layer fields |
| camera | camera, preserving projection/frame/keyframes |
| camera.keyframes[] | Root keyframes[] with target CAMERA |
| layers[].keyframes[] | Root keyframes[] with target LAYER and layer_id |
| camera_plan | Native camera family; canonical values are preserved, otherwise STATIC/CUSTOM is classified from structured keyframes |
| transition | Structured transition plus native family: EDITORIAL_WIPE→WIPE, CONTINUITY→CUSTOM, NOT_REQUIRED→CUT |
| motion_type / motion_rationale | Native motion metadata; unknown intent remains preserved |
| text_overlays[] | text_overlays[], exact text and placement preserved |
| spatial_mode / coordinate_space | Explicit runtime metadata |
| composition_type | Explicit native composition capability/family, authored by Phase B; never inferred from composition_id or prose |\n| Full Phase B scene | structured_visual_spec, exact source copy with approval/provenance |
| Masks, alpha, depth, 2.5D/3D, perspective and text | Additional required capabilities; unsupported adapters are blocked |

Keyframes are normalized into the native root keyframe list with target type, target ID, time, transform, interpolation/easing and original source keyframe. The original sidecar scene remains intact.

The adapter does not invent a composition type from composition_id. That field is a spec lookup identifier, not an execution capability. The runtime patch corrects the old fallback that conflated those meanings.

## 4. Preparation and execution order

1. Preserve and hash the immutable B→C delivery ZIP.
2. Validate the sidecar against its schema, canonical scene plan, asset manifest including asset-to-scene links, and approved A→B handoff.
3. Run scripts/prepare_runtime_visual_specs.py to create per-scene native visual specs and the mapping JSON.
4. Apply the v1.4 patch only to the verified v0.1.0 source already carrying Visual Intent Bridge v1.3.
5. Run the complete target TESTS suite.
6. Run Execution Core with both --visual-specs-dir and --visual-spec-mapping.
7. Inspect visual_execution_plan.json, composition_manifest.json, required capabilities and blockers.
8. Keep render_ready=false. Renderer execution is a separate gate.

## 5. Commands

Run from the Documentary Channels repository root:

~~~powershell
python scripts/validate_scene_visual_specs.py "delivery\vox_source\phase_b_planning\scene_visual_specs.json" --scene-plan "delivery\vox_source\phase_b_planning\scene_plan_v2.csv" --asset-manifest "delivery\planning\asset_manifest.csv" --asset-scene-links "delivery\planning\asset_scene_links.csv" --handoff "delivery\handoff\a_to_b_handoff.json"

python scripts/prepare_runtime_visual_specs.py --sidecar "delivery\vox_source\phase_b_planning\scene_visual_specs.json" --scene-plan "delivery\vox_source\phase_b_planning\scene_plan_v2.csv" --asset-manifest "delivery\planning\asset_manifest.csv" --asset-scene-links "delivery\planning\asset_scene_links.csv" --handoff "delivery\handoff\a_to_b_handoff.json" --output-dir "FASE_C_WORK\runtime_visual_specs" --mapping "FASE_C_WORK\runtime_visual_spec_mapping.json"
~~~

Runtime patcher audit (read-only):

~~~powershell
python PHASE_C_EXECUTION\PATCHES\apply_structured_visual_specs_bridge.py --root "D:\path\to\PRODUCTION_SYSTEM"
~~~

After verifying source version and backups:

~~~powershell
python PHASE_C_EXECUTION\PATCHES\apply_structured_visual_specs_bridge.py --root "D:\path\to\PRODUCTION_SYSTEM" --apply
python -m unittest discover -s TESTS -v
python CORE\execution_core.py --package "D:\path\to\approved_handoff.zip" --workspace "D:\path\to\FASE_C_WORK" --visual-specs-dir "D:\path\to\FASE_C_WORK\runtime_visual_specs" --visual-spec-mapping "D:\path\to\FASE_C_WORK\runtime_visual_spec_mapping.json"
~~~

The patcher backs up six source/test files, is idempotent and refuses unknown or partially patched states. Do not run it against the original ZIP; apply it to a verified extracted Production System copy.

## 6. Capability gates

The adapter emits explicit requirements for text overlays, masks, alpha compositing, depth layers, parallax, occlusion, 3D geometry/camera, perspective camera, editorial wipes and camera/layer keyframes. The built-in adapter profile is not expanded to claim these features. Missing capability evidence blocks execution; no silent downgrade is allowed.

## 7. Limits

This adapter establishes deterministic translation into the existing native Visual Interpreter input and preserves the original sidecar through the runtime manifest. It does not prove that a selected renderer executes those properties. The v0.1.0 Execution Core remains pre-render; renderer implementation, animation, media assembly, mux and final audiovisual QC remain pending.

The exact archive must still be patched and its full tests run in the target Windows Production System. Repository fixture tests are not a substitute for target homologation.
