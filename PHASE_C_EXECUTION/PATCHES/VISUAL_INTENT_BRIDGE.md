# FASE C — Visual Planning v2 Semantic Intent Bridge

**Version:** 1.3.0  
**Status:** patch implemented and tested against the exact supplied FASE C Execution Core v0.1.0 source archive.  
**Scope:** additive interpretation/preservation only; no rendering or animation execution.

## 1. Why this bridge exists

The supplied Visual Interpreter v0.1.0 reads structured visual-spec JSON for composition, layers, keyframes, camera, motion and transition. However, it does not expose all Phase B semantic fields as a first-class object. It also ignores the `animation_plan` array that the Timeline Builder already places in `timeline.json`.

This bridge adds two explicit outputs and carries them through composition:

- `visual_intent`: semantic scene purpose and constraints from Phase B, including camera plan, transition intent, on-screen text, continuity references and research status.
- `motion_intent_type`: exact Phase B requested-motion value, preserved separately from the interpreter's legacy normalized motion family.
- `animation_intents`: scene-linked entries preserved from `timeline.animation_plan`.
- `composition_manifest.json`: passes the semantic objects, requested motion type and report-level animation plan forward without reinterpretation.

The bridge keeps editorial meaning, animation intent and executable visual specifications separate.

## 2. Visual intent fields

When present, the interpreter preserves these fields in `scene.visual_intent`:

- `narrative_function`
- `visual_function`
- `visual_claim`
- `evidence_required`
- `visual_method`
- `visual_hierarchy`
- `camera_plan`
- `hero_elements`
- `supporting_elements`
- `background_surface`
- `layer_plan`
- `motion_rationale`

JSON-encoded arrays and objects are parsed into structured values. Ordinary descriptive prose remains a string. The original `source_fields` remains available.

These fields are not converted into executable layers, camera paths, keyframes or commands. In particular, `layer_plan` is semantic/planning data and does not replace the structured `layers` array in a visual-spec JSON file.

## 3. Requested-motion preservation

The supplied Visual Interpreter v0.1.0 does not recognize every documented Phase B motion value as a legacy motion family. For example, `DOCUMENT_REVEAL` can be normalized to `CUSTOM` for capability handling, while the original value remains only in `motion.source_value`. Bridge v1.3 adds a separate `motion_intent_type` copied exactly from Phase B `motion_type`, then carries it into `composition_manifest.json` as `motion.intent_type`. The legacy `family` field is not rewritten and no execution mode is inferred. This prevents a normalization fallback from erasing the requested creative intent.

The bridge also preserves the additional Phase B fields `transition`, `onscreen_text`, `continuity_refs` and `research_status` under `visual_intent`, alongside the previously supported semantic fields.

## 4. Animation plan handling

The existing Timeline Builder preserves rows from `vox_source/plans/animation_plan.csv` in `timeline.animation_plan[].source_fields`. The bridge now:

- indexes entries by `scene_id`;
- attaches matching entries to `scene.animation_intents`;
- exposes known semantic fields: `action`, `static_elements`, `camera`, `parallax`, `continuity_constraints`, `prompt` and `notes`;
- parses JSON-encoded lists/objects in those fields;
- preserves every original field, including unknown provider-specific extensions;
- retains entries without a `scene_id` in the report and emits a warning;
- rejects an animation entry that references a scene absent from the timeline.

Every entry is marked `PRESERVED_NOT_EXECUTED`. A prompt, action description, camera label or parallax note is not treated as an executable instruction. Existing visual-spec JSON remains the source for structured composition, camera, motion, transition and keyframe data. Approval fields are preserved, never promoted by this bridge.

## 5. Composition manifest continuity

The supplied Composition Engine v0.1.0 previously copied a fixed subset of scene fields and therefore omitted the new `visual_intent` and `animation_intents` objects. The patch now validates their container types and copies them unchanged into each composition scene. It also preserves the report-level `animation_plan`, including unassigned entries. Legacy visual plans without these fields remain accepted and receive an explicit `NOT_PROVIDED` animation-plan state.

No semantic field is converted into an executable command by this pass-through.

## 6. Safety and authority boundaries

- FASE B remains the authority for visual intent and approval state.
- FASE C may validate whether an engine can implement a request; it may not rewrite the intended scene.
- The bridge does not approve stills or animation clips.
- The bridge does not submit image-to-video jobs.
- The bridge does not invent missing layers, camera moves, parallax, keyframes or transitions.
- `render_ready` remains `false`.
- No renderer, muxer or final QC is invoked.

## 7. Installation

The patcher targets a Production System root containing `CORE/visual_interpreter.py`, `CORE/composition_engine.py`, `TESTS/test_visual_interpreter.py` and `TESTS/test_composition_engine.py`.

First run a read-only audit:

```powershell
python .\apply_visual_intent_bridge.py --root "D:\YT CANAL DARK\DOCUMENTARY_CHANNELS\FASE_C_EXECUCAO_TECNICA\PRODUCTION_SYSTEM"
```

If the audit reports that the patch is applicable, apply it explicitly:

```powershell
python .\apply_visual_intent_bridge.py --root "D:\YT CANAL DARK\DOCUMENTARY_CHANNELS\FASE_C_EXECUCAO_TECNICA\PRODUCTION_SYSTEM" --apply
```

The patcher creates `.pre_visual_intent_bridge.bak` backups beside all four target files before writing. It is idempotent and refuses partial/unknown patch states rather than guessing. It changes only:

- `CORE/visual_interpreter.py`
- `TESTS/test_visual_interpreter.py`
- `CORE/composition_engine.py`
- `TESTS/test_composition_engine.py`

Then run the target package's test suite:

```powershell
python -m unittest discover -s TESTS -v
```

The patcher does not change the supplied source ZIP and should be applied only to a working installation/copy after its source version has been checked.

## 8. Validation evidence

Applied to an isolated temporary copy extracted from the exact supplied archive:

- Source: `FASE_C_EXECUTION_CORE_v0.1.0.zip`
- SHA-256: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`
- Visual Interpreter tests after patch: **9/9 passed**.
- Composition Engine tests after patch: **10/10 passed**.
- Full Execution Core source test suite after patch: **51/51 passed**.

New regression coverage verifies:
1. semantic Phase B fields are exposed as structured `visual_intent`;
2. prose is not converted into camera or motion commands;
3. scene-linked animation entries are exposed as unexecuted intent;
4. JSON list fields are parsed while unknown source fields remain preserved;
5. entries without a scene are retained with a warning.

This was a Linux temporary-copy source test. It is not evidence that the patch has been installed on the user's Windows machine or that a real episode has been homologated.

## 9. Remaining gaps

This bridge closes only the semantic-intent and animation-plan interpretation gap described here. It does not close:

- real engine profiles/capabilities and project-specific implementations for the five Global Dossiers models;
- episode_config ingestion and validation;
- direct asset metadata consumption by the renderer (the current Execution Core orchestrator already runs the Asset Registry eligibility gate before composition);
- actual procedural/I2V/3D animation implementations;
- render, assembly, mux and audiovisual QC.

These remain separate engineering tasks and must not be implied as solved by this patch.


---

## 10. Structured Visual Specs Runtime Bridge v1.4.0 (additive follow-on)

The v0.1.0 Visual Interpreter already reads native per-scene visual-spec JSON through visual_specs_dir and composition_spec_path. The v1.4 patch does not create another interpreter. It connects the new Phase B sidecar to that existing path.

The repository adapter and CLI:
- validate the Phase B sidecar, scene plan, asset-to-scene links and approved A→B handoff;
- write one normalized native visual-spec JSON per scene;
- preserve the exact Phase B scene object, including text overlay placement and approval reference;
- normalize camera/layer keyframes into root keyframes with explicit target type and ID;
- emit a scene-to-file mapping consumed by the Execution Core.

The external v1.4 patch extends six source/test files:
- Visual Interpreter: preserves text overlays and the full structured sidecar, adds explicit capability requirements, and no longer mistakes composition_id (a lookup key) for composition_type.
- Composition Engine: validates and preserves text overlays and the approved structured sidecar in the composition manifest.
- Execution Core: accepts --visual-specs-dir and --visual-spec-mapping, attaches exact per-scene spec references to the derived timeline, and passes the spec directory to the existing Visual Interpreter.

Additional requirements for masks, alpha compositing, depth, parallax, occlusion, 3D geometry/camera, perspective, editorial wipes and camera/layer keyframes are fail-closed. Existing adapter profiles are not expanded to claim these features.

The runtime keeps the structured source record marked PRESERVED_NOT_EXECUTED. Passing the interpreter and composition-plan gates does not prove that a renderer implements these properties. render_ready remains false.

Read-only audit:

~~~powershell
python PHASE_C_EXECUTION\PATCHES\apply_structured_visual_specs_bridge.py --root "D:\path\to\PRODUCTION_SYSTEM"
~~~

Apply only to a verified v0.1.0 Production System already carrying Visual Intent Bridge v1.3, after checking the source archive hash and backing up the working installation:

~~~powershell
python PHASE_C_EXECUTION\PATCHES\apply_structured_visual_specs_bridge.py --root "D:\path\to\PRODUCTION_SYSTEM" --apply
python -m unittest discover -s TESTS -v
~~~

The patcher creates separate .pre_structured_visual_specs_bridge.bak backups beside all six target files, is idempotent, and refuses unknown or partial source states. It must not modify the original ZIP.

Detailed source-level test evidence and limits are recorded in CORE/SCENE_VISUAL_SPECS_RUNTIME_BRIDGE_VALIDATION_REPORT_v1.0.0.md. The target Windows Production System has not yet been updated or homologated.
