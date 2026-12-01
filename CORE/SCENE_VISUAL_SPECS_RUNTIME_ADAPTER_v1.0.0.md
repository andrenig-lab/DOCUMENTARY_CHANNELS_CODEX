# Structured Scene Visual Specs → FASE C Bridge v1.0.0

**Status:** implemented as a repository adapter plus a source patcher for the supplied v0.1.0 runtime after Visual Intent Bridge v1.3.0.  
**Execution status:** transport and validation only. Layers, transforms, camera keyframes, masks, transitions and text remain NOT EXECUTED.  
**Active delivery contract:** Vox B→C v1.1.0 remains unchanged.

## 1. Components

- Python adapter: `CORE/documentary_core/adapters/scene_visual_specs_v1_0.py`
- Adapter tests: `CORE/tests/test_scene_visual_specs_adapter.py`
- External runtime patcher: `PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py`
- Patcher tests: `CORE/tests/test_structured_visual_specs_bridge_patcher.py`
- Source sidecar contract: `TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.0.md`

## 2. Required order

1. Preserve and hash the original B→C ZIP.
2. Validate the sidecar against its JSON Schema, canonical scene plan, asset manifest and approved A→B handoff using `scripts/validate_scene_visual_specs.py`.
3. Load the source timeline and canonical scene-plan rows.
4. Call `attach_structured_visual_specs(...)` with the authoritative episode, channel, handoff and locked visual-model IDs.
5. Stop if `accepted` is false. Do not write a partially adapted timeline.
6. Supply the returned timeline to the existing v1.3-patched Visual Interpreter.
7. The v1.4 patcher preserves the structured scene record in `visual_execution_plan.json`.
8. The Composition Engine validates identity/approval and preserves the same record in `composition_manifest.json`.
9. Keep `render_ready=false`; no renderer command is created by this bridge.

## 3. Exact adapter boundary

For every scene, the adapter performs an opaque copy:

`planning/scene_visual_specs.json#scenes[scene_id]`  
→ `timeline.scenes[scene_id].source_fields.structured_visual_spec`

It does not flatten, rename, approximate, interpolate or derive any field. It checks:
- sidecar schema version and authoritative episode/channel/handoff/model identity;
- exact one-to-one scene identity across source scene plan, sidecar and runtime timeline;
- chapter and chapter-local start/end time equality;
- locked episode model equality;
- `APPROVED_FOR_PHASE_C` and a non-empty approval reference;
- no overwrite of a pre-existing structured visual spec.

The adapter's acceptance report is `STRUCTURED_SPEC_ATTACHED_NOT_EXECUTED`. It assumes the full sidecar schema/asset/handoff validator has already passed; it does not replace that validator.

## 4. External v1.4 patcher

The patcher targets only a Production System already carrying the v1.3 Visual Intent Bridge. It verifies v1.3 markers and exact insertion anchors in all four target files. It refuses an unknown source or partial v1.4 patch.

Default audit (read-only):

```powershell
python .\apply_structured_visual_specs_bridge.py --root "D:\path\to\PRODUCTION_SYSTEM"
```

Apply only after audit succeeds and the target source archive/version has been independently verified:

```powershell
python .\apply_structured_visual_specs_bridge.py --root "D:\path\to\PRODUCTION_SYSTEM" --apply
python -m unittest discover -s TESTS -v
```

The patcher creates `.pre_structured_visual_specs_bridge.bak` beside each of the four target files. It is idempotent. It must not be run against the original ZIP or an unverified installation.

## 5. What this proves

Repository unit tests can prove:
- the sidecar is attached to the correct timeline scene without field changes;
- provenance, scene, timing and model drift block adaptation;
- unapproved or malformed records block the v1.4 runtime bridge;
- the Visual Interpreter output and Composition Engine manifest preserve the exact sidecar object and explicitly label it `PRESERVED_NOT_EXECUTED`.

The patcher tests use source-shaped fixtures. They do not substitute for running the patcher against the exact supplied archive and executing that archive's real Visual Interpreter/Composition Engine tests.

## 6. Remaining gate

The next gate is target-source homologation against `FASE_C_EXECUTION_CORE_v0.1.0.zip` with SHA-256 `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`, followed by runtime inspection of the actual composition manifest. Only after that should a renderer adapter be designed. The current runtime does not prove support for alpha compositing, masks, camera keyframes, 2.5D parallax, 3D geometry, transition rendering or text layout.
