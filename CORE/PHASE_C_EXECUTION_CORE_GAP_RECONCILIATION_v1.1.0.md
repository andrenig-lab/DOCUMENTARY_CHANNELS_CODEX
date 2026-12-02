# FASE C Execution Core — Source Gap Reconciliation v1.1.0

**Basis:** supplied FASE C Execution Core v0.1.0 source archive, source-level regression work and repository-side contract audit.  
**External source SHA-256:** `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.  
**Boundary:** isolated-copy tests only; no user Windows installation or real episode homologation.

## 1. Pre-render orchestration already present

The integrated `execution_core.py` already:
- aggregates per-scene `required_engine_capabilities` before adapter selection;
- runs Asset Registry eligibility validation before composition;
- stops on missing/unsupported capabilities or ineligible assets.

These are implemented orchestration gates, not missing modules. The remaining issue is that declared adapter capability profiles are not proof of project-specific renderer implementations.

## 2. Visual Intent Bridge v1.3.0

The bridge now carries the following information through Visual Interpreter and Composition Engine:

- Phase B semantic intent: narrative/visual function, claim, evidence, method, hierarchy, camera plan, layer plan, motion rationale, transition intent, on-screen text, continuity references, research status and notes.
- Exact Phase B `motion_type` as `motion_intent_type`, then as `motion.intent_type` in the composition manifest.
- Scene-linked animation-plan entries, including action, static elements, camera, parallax, continuity constraints, prompt, status and duration.
- Complete original animation `source_fields`, including unknown extensions.
- Report-level assigned and unassigned animation entries.

The source interpreter's legacy motion-family normalization remains unchanged. If it normalizes an unrecognized Phase B value to `CUSTOM`, the original requested value is now retained separately; no execution mode or keyframes are inferred.

Animation intent is marked `PRESERVED_NOT_EXECUTED`. Descriptive action/prompt/camera/parallax text is not converted to executable actions. Approval states are not promoted and `render_ready` remains false.

## 3. Source-level regression evidence

The bridge transformations were applied to an isolated temporary copy of the exact supplied source archive. The original archive and extracted source tree were not modified.

- Visual Interpreter tests: **10/10 passed**.
- Composition Engine tests: **11/11 passed**.
- Full Execution Core suite: **51/51 passed**.

The repository patcher fixture tests separately cover read-only audit, explicit apply, backups, idempotence, partial-state refusal and requested-motion passthrough.

Evidence: `PHASE_C_EXECUTION/PATCHES/VISUAL_INTENT_BRIDGE_TEST_REPORT_v1.3.0.md`.

## 4. Proposed Scene Composition Schema v1.2.0 and Vox Exporter v1.1.0

The proposal now separates:
- Phase B requested motion (`motion.intent_type`);
- Phase C execution mode (`motion.mode`);
- Phase C resolved camera family;
- descriptive animation intent versus structured executable element actions;
- descriptive layer/camera/transition/text intent versus normalized structured composition.

The three previously open metadata gaps are resolved:
- `visual_function`: 12 values explicitly listed in `VISUAL_PLANNING_WORKFLOW.md`;
- `visual_method`: nine resource categories from `SCENE_PLAN_DATA_DICTIONARY_v2.md`, mapped to stable tokens in `VISUAL_TAXONOMY_v1.0.0.md`;
- `channel_id`: sourced from the validated A→B envelope at `handoff/a_to_b_handoff.json`, with matching episode ID. The exporter copies channel/handoff IDs into the manifest and preserves the envelope plus hash.

Unknown taxonomy values block. Legacy `motion_type=NONE` is treated only as an absence marker. The schema validator checks v1.2.0, channel consistency across scenes and correspondence with the episode envelope.

Still unresolved:
- explicit normalized layer, camera, transition and text-overlay source structures;
- spatial mode may remain unresolved and must not be guessed;
- the proposed schema is design-time and is not adopted as the active B→C contract.

Exporter v1.1.0 retains the operational Vox B→C v1.1.0 candidate and adds validated channel provenance as additive metadata. It requires the A→B envelope and canonical Phase B taxonomy. See `CORE/VOX_BC_EXPORTER_v1.1.0.md` and `CORE/VOX_BC_EXPORTER_TEST_REPORT_v1.1.0.md`.

The repository Core suite at commit `51838da8b33e7cf724be4ebd1492480ea152aba2` passed **60/60 on Ubuntu and 60/60 on Windows**, with wheel package audit passing on both platforms. Agent Skills Validation also passed. This validates the repository source, not the user's local Windows installation.

## 5. Remaining engineering gates

1. Define structured source formats for normalized layers, camera, transitions and text overlays; validate that source structures preserve every authored constraint without inference.
2. Reconcile/apply Bridge v1.3.0 against the exact active Windows Production System source version; no local installation has been performed.
3. Implement and verify production adapters for each required visual model/module/composition; declared capabilities alone are insufficient.
4. Implement animation execution, render orchestration, asset resolution at render time, media assembly and audio mux.
5. Implement final audiovisual QC and perform a real episode homologation only when the required Phase A/B package and runtime prerequisites exist.

No production render, animation, mux, final QC or real episode is claimed.
