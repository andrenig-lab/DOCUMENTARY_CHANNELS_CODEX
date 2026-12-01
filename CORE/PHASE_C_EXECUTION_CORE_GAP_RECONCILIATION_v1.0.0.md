# FASE C Execution Core — Source Gap Reconciliation v1.0.0

**Basis:** direct inspection of the supplied `FASE_C_EXECUTION_CORE_v0.1.0.zip` source archive.  
**SHA-256:** `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.  
**Boundary:** source-level audit only; not target-Windows installation or render homologation.

## 1. Engine capability aggregation — present in the integrated orchestrator

The standalone `engine_adapters.py` module reads a root-level `required_engine_capabilities` list from its input JSON. It does not aggregate per-scene values itself.

However, the integrated `execution_core.py` does aggregate them before calling the adapter selector:

- `_adapter_requirements(visual_plan)` unions every scene's `required_engine_capabilities`;
- writes the result to `engine_requirements.json`;
- passes that file to `build_adapter_report()`;
- validates the selected adapter against the union in `_validate_selected_adapter()`.

The supplied source tests include `test_requirements_are_union_of_scene_capabilities` and capability-mismatch gate tests. Therefore, **per-scene capability aggregation is implemented in the Execution Core orchestration path**. Treating it as an open GAP-CAP-01 in the integrated path would be inaccurate. Direct CLI use of `engine_adapters.py` still requires a pre-aggregated input file.

## 2. Asset eligibility — present as an orchestration gate

The Composition Engine does not itself read `asset_registry.json`. The integrated `execution_core.py` performs `validate_asset_eligibility(visual_plan, registry)` after Visual Interpreter and before adapter selection/composition.

For every scene, the gate checks:
- asset references exist in the registry;
- each asset is linked to that scene;
- each referenced asset has `render_eligible=true`.

A blocked result stops the pipeline before engine selection. The source tests cover missing links, unknown assets, non-eligible approvals and scenes without asset references.

Therefore, **registry eligibility is checked in the integrated pre-render pipeline**. Direct calls to `composition_engine.py` alone do not reproduce that orchestration gate; renderer-side asset resolution and metadata use remain future work.

## 3. Real engine implementation — still open

The built-in FFmpeg and Remotion profiles declare a limited set of general media features. They do not declare the Global Dossiers model/module/composition capabilities needed by the inspected visual plans, and a capability declaration is not proof of a project-specific implementation.

The successful synthetic end-to-end probe used an explicitly test-only adapter profile that declared the fixture's required capabilities and had no rendering commands. That validates the gate wiring only. It does not establish that FFmpeg, Remotion or another engine can render the five visual models.

## 4. Semantic intent and animation-plan flow — partially addressed by Bridge v1.2

The unpatched Visual Interpreter v0.1.0 did not emit all Phase B semantic fields as a first-class object and did not consume the Timeline Builder's `animation_plan[]` array.

The Visual Intent Bridge v1.2 patch adds:
- scene-level `visual_intent`;
- scene-linked `animation_intents`;
- report-level preservation of assigned and unassigned animation entries;
- explicit `PRESERVED_NOT_EXECUTED` status.

The Composition Engine v0.1.0 previously copied a fixed subset of scene fields. Bridge v1.2 adds validation and pass-through of `visual_intent`, `animation_intents` and report-level `animation_plan` into `composition_manifest.json`.

These patch changes were applied to an isolated copy of the supplied source for regression testing. The user's installed Windows runtime has not been changed or verified.

## 5. Remaining source-level work

1. Apply/reconcile Bridge v1.2 against the exact active Production System version on the target Windows machine.
2. Validate structured visual-spec schemas and ensure unsupported fields are preserved/reported rather than treated as executable.
3. Ingest and validate `episode_config.json` where required by the approved contract.
4. Decide whether normalized/source transcript cross-checking must be added to the current runtime.
5. Implement and test actual project-specific render adapters for each required model/capability.
6. Build render, assembly, mux and audiovisual QC stages; keep `render_ready=false` until these exist and pass.

No real episode, production renderer, final render or audiovisual QC is claimed by this reconciliation.
