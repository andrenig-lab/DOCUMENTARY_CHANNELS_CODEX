# Structured Visual Specs Runtime Bridge — Validation Report v1.0.0

> **Scope note:** this report records the earlier runtime-adapter validation and its original sidecar fixture. It predates schema v1.0.1, the explicit non-placeholder `composition_type` requirement, and the combined Vox-export orchestration candidate. It does not validate the newer end-to-end sidecar → exporter → index path. See `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md` for current status.

**Repository branch:** architecture/portable-agent-skills  
**PR:** #5 — open, Draft, unmerged.  
**Exact source archive:** FASE_C_EXECUTION_CORE_v0.1.0.zip  
**SHA-256:** febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3  
**Scope:** native visual-spec translation, Visual Interpreter, Composition Engine and Execution Core mapping. No renderer implementation or real episode render.

## 1. Corrected architecture

Inspection of the exact v0.1.0 source showed that Visual Interpreter already accepts visual_specs_dir and resolves per-scene composition_spec_path / visual_spec_path. It already reads native layers, camera, motion, transition and keyframes.

The new adapter therefore translates the Phase B sidecar into that native format instead of introducing a parallel interpreter.

## 2. Adapter behavior

The repository now contains:
- CORE/documentary_core/adapters/scene_visual_specs_v1_0.py
- scripts/prepare_runtime_visual_specs.py
- scripts/validate_scene_visual_specs.py
- PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py
- CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md

For each approved scene it writes a native runtime visual-spec JSON and a scene mapping. It preserves the full Phase B scene record, exact text overlays and source keyframes. Camera/layer keyframes are normalized with explicit target type and ID.

The mapping is bound to episode, channel, handoff, visual model, scene ID, chapter and local scene interval. The Execution Core patch checks the runtime spec file, sidecar approval, source provenance, model identity, asset path safety, scene mapping and exact scene timing before attaching the file to the derived timeline.

## 3. Exact-source validation in an isolated copy

The source ZIP was extracted to an isolated working copy after its SHA-256 matched the value above. The original ZIP was not modified.

- Original v0.1.0 suite before changes: 44/44 passed.
- Isolated source copy after the v1.4 runtime changes and eight new regression tests: 52/52 passed.
- End-to-end synthetic runtime-spec smoke: Visual Interpreter loaded the per-scene JSON through visual_specs_dir; text overlays and the complete structured Phase B scene survived into visual_execution_plan.json.
- Composition Engine smoke: text overlays and the original structured scene survived into composition_manifest.json.
- Execution Core mapping checks: valid scene mapping attached; scene drift, timing drift and provenance drift were rejected.
- The synthetic run remained pre-render; render_ready stayed false.

These tests exercised the actual Visual Interpreter, Composition Engine and Execution Core v0.1.0 source in an isolated copy. They did not run a renderer or a real episode.

## 4. Repository CI

**Core tests — run 46569420885**
- Python 3.12 / Ubuntu: 74/74 passed.
- Python 3.12 / Windows: 74/74 passed.
- Wheel build and adapter packaging checks: passed.

**Agent Skills Validation — run 46569420783**
- Passed.
- Skill metadata, reference integrity, contract tests and Phase B homologation checks completed successfully.

The patcher itself is also exercised by repository tests using source-shaped fixtures, including read-only audit, six-file patch, idempotence and refusal of unknown/partial source states.

## 5. Important limitation

The v1.4 patcher has not yet been applied to the user's Windows Production System. The exact-source test was performed in an isolated working copy using the same runtime changes; the patcher was separately tested in CI against source-shaped fixtures.

Therefore:
- repository implementation and exact-source behavior are validated;
- target Windows installation remains pending;
- a real exported B→C package has not yet been passed through the complete patched Execution Core;
- renderer execution, 2D/2.5D/3D animation, mux and audiovisual QC remain pending.

The additional capability requirements for masks, alpha, depth, parallax, occlusion, 3D, perspective, editorial wipes and camera/layer keyframes are fail-closed. No adapter profile was upgraded to claim support without evidence.

## 6. Exporter package layout cross-check

The exporter-generated synthetic B→C artifact from run 46569007911 was inspected (nested ZIP SHA-256: 292c2ba2b8f7b0f11efc4eea9906085e17bb80727c5fd8ef78268804345e89af). It confirmed these delivery paths:

- preserved Phase B sidecar location: vox_source/phase_b_planning/scene_visual_specs.json;
- preserved source scene plan: vox_source/phase_b_planning/scene_plan_v2.csv;
- normalized asset manifest: planning/asset_manifest.csv;
- asset-to-scene associations: planning/asset_scene_links.csv;
- approved A→B handoff: handoff/a_to_b_handoff.json.

The synthetic fixture also demonstrated a shared asset whose primary manifest scene is SC001 but whose explicit asset_scene_links.csv associates it with SC002. The adapter CLI and schema preflight now accept this separate link file through --asset-scene-links. A repository CLI regression test covers that path.

The synthetic exporter fixture did not include an opted-in scene_visual_specs.json, so this confirms the export layout and shared-asset linkage contract, not a production sidecar export.
