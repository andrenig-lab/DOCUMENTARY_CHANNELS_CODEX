> **SUPERSEDED / CORRECTION NOTICE (2026-12-01):** This historical v1.3.0 report contains an inaccurate statement in section 1 suggesting the pristine Execution Core v0.1.0 source already includes Visual Intent Bridge v1.3 support. Direct inspection confirms that the pristine source has native visual-spec loading, layers and keyframes, but no first-class `visual_intent` object or structured `text_overlays` array. The semantic bridge is a separate patch. See `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.4.0.md`, which supersedes the incorrect statement and records the source/patch boundaries.

# FASE C Execution Core — Source Gap Reconciliation v1.3.0

**Supersedes:** CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.2.0.md  
**Source package:** FASE_C_EXECUTION_CORE_v0.1.0.zip  
**SHA-256:** febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3  
**Boundary:** repository implementation and isolated source-copy validation; target Windows installation and renderer production remain pending.

## 1. Existing FASE C capabilities confirmed in the original source

The exact v0.1.0 package already includes:
- Pre-render capability aggregation and Asset Registry eligibility gates.
- Visual Intent Bridge v1.3.0 support for preserving Phase B semantic intent and requested motion.
- Native Visual Interpreter ingestion through visual_specs_dir and per-scene composition_spec_path / visual_spec_path.
- Native root visual-spec fields for layers, camera, motion, transition and keyframes.
- Composition Engine validation and deterministic composition-manifest generation.
- Execution Core orchestration of timeline, visual interpretation, composition planning and pre-render gates.

The previous gap statement that the Visual Interpreter had no native visual-spec ingestion path was incorrect. The missing work was a deterministic translation from the new Phase B sidecar into the existing native format, plus an Execution Core path to attach and load the generated per-scene files.

## 2. Structured sidecar adapter implemented

The repository now contains:
- CORE/documentary_core/adapters/scene_visual_specs_v1_0.py
- scripts/prepare_runtime_visual_specs.py
- scripts/validate_scene_visual_specs.py
- TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.0.md
- TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.0.schema.json
- PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py
- CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md

The adapter:
1. validates approved A→B provenance, episode/channel/handoff/model identity, scene/chapter/local timing and asset-to-scene links;
2. writes one native visual-spec JSON per scene;
3. copies layers, camera, transitions and text overlays without discarding source values;
4. normalizes camera and layer keyframes into the existing root keyframe list with explicit target type/ID and retained source keyframes;
5. retains the complete Phase B scene object and approval reference;
6. emits a scene-to-file mapping with episode/channel/handoff/model, scene, chapter and local-time provenance.

## 3. Runtime bridge v1.4.0

The v1.4 patch extends six source/test files in the v0.1.0 Production System:
- Visual Interpreter: validates and preserves text overlays and the complete structured sidecar; unions explicit additional capability requirements; corrects composition_id/spec-file lookup being conflated with composition_type.
- Composition Engine: validates and preserves text overlays and approved source sidecar in composition_manifest.json.
- Execution Core: accepts visual_specs_dir and visual_spec_mapping, verifies exact scene/chapter/local-time/model/provenance matching and safe spec paths, attaches spec references to the derived timeline and passes the directory to the existing Visual Interpreter.

The bridge preserves source intent and reports PRESERVED_NOT_EXECUTED. It does not create renderer commands or assert that an adapter can execute masks, alpha, parallax, 3D geometry, perspective, editorial wipes, text layout or camera/layer keyframes. These remain explicit capability gates.

Vox B→C v1.1.0 remains unchanged. The new sidecar and runtime mapping are additive artifacts.

## 4. Validation evidence

Exact source archive hash verified. In an isolated extracted copy:
- Original v0.1.0 suite: 44/44 passed.
- After equivalent v1.4 runtime changes and eight new regression tests: 52/52 passed.
- Synthetic Visual Interpreter → Composition Engine smoke passed; text overlays and the original structured scene survived into the composition manifest.
- Execution Core mapping accepted a correct scene mapping and rejected scene, time and provenance drift.
- render_ready remained false.

Repository CI:
- Core tests run 46569007911: Python 3.12 Ubuntu 72/72; Windows 72/72.
- Agent Skills Validation run 46569007815: passed.
- Runtime patcher tests cover audit-only mode, six-file patch, idempotence and refusal of unknown/partial source states using source-shaped fixtures.

Detailed evidence and limits: CORE/SCENE_VISUAL_SPECS_RUNTIME_BRIDGE_VALIDATION_REPORT_v1.0.0.md.

## 5. Still pending

- Apply the v1.4 patcher to the user's verified Windows Production System copy.
- Run the complete target TESTS suite on that installation.
- Prepare runtime specs from a real approved B→C episode package.
- Execute the complete patched Execution Core against that package and inspect the actual visual_execution_plan.json, composition_manifest.json and capability blockers.
- Develop and homologate renderer adapters for the five Global Dossiers visual models.
- Implement animation execution, render orchestration, media assembly, mux and final audiovisual QC.
- Do not claim 2D/2.5D/3D support until the corresponding engine adapter has explicit capability evidence and a rendered test.

## 6. Next engineering gate

Target Windows homologation of the v1.4 runtime bridge using the exact verified v0.1.0 source and a real approved B→C package. Only after that gate passes should work move to model-specific renderer adapters. The original ZIP remains immutable; all patching is performed on a separately backed-up extracted Production System copy.
