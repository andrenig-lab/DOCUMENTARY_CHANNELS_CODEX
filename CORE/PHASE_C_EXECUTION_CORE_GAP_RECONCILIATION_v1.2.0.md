# FASE C Execution Core — Source Gap Reconciliation v1.2.0

**Supersedes:** `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.1.0.md`  
**Basis:** supplied Execution Core v0.1.0 source, Visual Intent Bridge v1.3.0 isolated-copy tests, repository-side contracts and the new structured visual sidecar.  
**Boundary:** no target-Windows installation, production adapter, renderer, mux or real episode is claimed.

## 1. Already implemented and tested

- Pre-render capability aggregation and Asset Registry eligibility gates exist in the supplied Execution Core.
- Visual Intent Bridge v1.3.0 preserves Phase B semantic intent, requested motion, transition/text/continuity/research fields and scene-linked animation-plan source records through Composition Engine.
- Descriptive animation intent is marked `PRESERVED_NOT_EXECUTED`; no prose-to-keyframe inference occurs.
- The exporter emits deterministic synthetic B→C packages; the exact supplied Preflight v0.2.2 and Execution Core v0.1.0 accepted the synthetic package through composition-plan validation, ending `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`.
- Visual taxonomy and A→B channel provenance are validated; the corrected Scene Composition schema patch v1.2.1 fixes the version constant mismatch in historical v1.2.0.

## 2. Newly closed: structured visual source contract

The repository now contains:
- `TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.0.md`;
- `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.0.schema.json`;
- `PHASE_B/VISUAL_PLANNING_V2/scene_visual_specs_template.v1.0.0.json`;
- `TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_VISUAL_SPECS_MAPPING_v1.0.0.csv`;
- `scripts/validate_scene_visual_specs.py` and focused tests.

The sidecar makes explicit:
- layer asset identity, role, unique z-order, position, rotation, scale, anchor, bounds, masks and depth;
- scene spatial mode and coordinate space;
- camera projection, frame, coordinate space, focus target and timed keyframes;
- transition type, next-scene target, duration, direction/mask and easing;
- exact text, language, authority, style reference, normalized placement, z-order, alignment and no-truncation policy;
- explicit DRAFT / APPROVED_FOR_PHASE_C / BLOCKED status and approval-log reference.

The validator can cross-check scene IDs, chapters, local times and model lock against the source scene plan, and layer/mask IDs against the asset manifest. Keyframes are scene-relative; scene intervals remain chapter-local.

## 3. What this closes — and what it does not

Closed at contract/design-time level:
- missing structured source format for layers;
- missing structured camera trajectory format;
- missing normalized transition format;
- missing exact text-overlay authority and placement format;
- no-inference and fail-closed validation rules for these structures.

Not yet closed:
- mapping this engine-neutral sidecar into the exact FASE C v0.1.0 visual-spec JSON contract;
- runtime discovery of the sidecar by the current Execution Core;
- verified production adapter profiles and project-specific renderer implementations for each Global Dossiers model;
- procedural animation execution, 2.5D parallax/occlusion, Blender 3D scene execution;
- render orchestration, media assembly, mux and final audiovisual QC.

The current exporter preserves the entire Phase B planning tree under `vox_source/phase_b_planning/`, but does not place the new sidecar into the Execution Core's optional runtime visual-spec directories. See `CORE/VOX_BC_EXPORTER_STRUCTURED_VISUAL_SIDECAR_ADDENDUM_v1.0.0.md`.

## 4. Compatibility and authority

- Vox B→C v1.1.0 remains the operational candidate.
- Scene Composition v1.2.1 and Scene Visual Execution Specs v1.0.0 are additive design-time specifications.
- The sidecar is not mandatory for legacy B→C v1.1.0 packages unless the handoff explicitly opts into structured visual execution.
- FASE B authors/approves visual structures; FASE C validates capabilities and maps supported structures. FASE C may not invent missing values or alter approved visual intent.
- Fern does not inherit Global Dossiers model IDs or model manuals. A Fern structured sidecar may only be approved after its own visual direction is defined.

## 5. Validation evidence

Repository CI after the structured sidecar implementation passed:
- Agent Skills Validation: [run 46566419669](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46566419669), including 19/19 structured visual-spec tests on Ubuntu and Windows, template validation, schema parsing, validator compilation, 22 Skills with zero authoring gaps, 52 references with zero missing, 20/20 scene-composition tests, 12/12 handoff tests and Phase B homologation.
- Core regression: [run 46566419666](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46566419666), including 60/60 Core tests and wheel packaging verification on Ubuntu and Windows.

Detailed evidence and scope limits: `CORE/SCENE_VISUAL_SPEC_VALIDATION_REPORT_v1.0.0.md`.

These are repository/CI results. They do not mean the sidecar is integrated into the Execution Core or that any renderer/production output has been tested.

## 6. Next engineering gate

Implement the dedicated FASE C sidecar adapter against the exact supplied Execution Core v0.1.0 source. It must be fail-closed, preserve source values, emit a field-by-field mapping report, and prove positive/negative cases through the actual Visual Interpreter and Composition Engine. Do not mark render-ready as part of this adapter stage.
