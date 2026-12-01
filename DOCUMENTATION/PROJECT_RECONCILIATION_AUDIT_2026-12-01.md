# Project Reconciliation Audit — First-Conversation Authority

**Updated:** 2026-12-01  
**Authority:** complete first conversation only  
**Repository:** `andrenig-lab/Documentary_Channels`  
**PR:** #5 — open, Draft, unmerged

## 1. Scope and authority

This audit uses:
- `Texto colado(2).txt` as the complete first conversation and sole historical authority;
- `Texto colado(1).txt` only as a fragment of that first conversation;
- `Texto colado(3).txt` only as an untrusted second-conversation work log;
- the live repository, original source packages and actual CI/source evidence to verify what was implemented.

The second conversation is not authoritative. Its summaries, interpretations, approvals and claims do not establish project decisions. A later assistant's summary or claimed correction is also not authority. Work introduced after the first conversation is retained only if it is compatible with the first conversation and independently verified.

## 2. Exact first-conversation checkpoint

The first conversation ends at lines 5,442–5,445. The approved next task is:

**Run an integrated synthetic production simulation through the Skills and phase contracts, from an approved editorial package through visual planning to technical delivery, without depending on Codex or external services.**

The project state at that point:
- Focus: **FASE B — Laboratório Vox**, within DOCUMENTARY_CHANNELS.
- Global Dossiers visual identity: five approved independent models.
- Fern visual identity: not defined and not approved.
- Portable Skills: 22 packages reported as statically authored/validated.
- Cross-Skill handoff contract: first version and 12 synthetic tests reported as implemented and CI-approved in run #82.
- Codex: not started; explicitly deferred until the specification/Skills/contracts and their independent integration checks are ready.
- PR #5: reported open, Draft and unmerged. Current state is checked separately below.

The first conversation's final task is the continuation point. Do not restart architecture design, re-open already settled decisions or jump straight to renderer implementation.

## 3. What the second conversation got wrong at the start

The second conversation begins with an inaccurate reconstructed state:
- it says the general architecture and phase contracts are still pending;
- it repeats a "rebuild the Skill-base from zero" framing;
- it describes the visual pipeline as exclusively Text-to-Image → Image-to-Video.

These statements conflict with the later approved state in the first conversation. The first conversation had already approved preserving the Core, a portable integrated architecture and multiple execution paths. It also explicitly clarified that Image-to-Video is optional, not the universal basis of every model or scene.

The user corrected the second conversation's starting point there. Nevertheless, that correction does not make the rest of the second conversation authoritative. Its later work is treated as candidate implementation and must be checked against source code, contracts and tests.

## 4. Repository baseline inspected

Live GitHub inspection confirms:
- Repository: `andrenig-lab/Documentary_Channels`.
- Default branch: `main`.
- Development branch: `architecture/portable-agent-skills`.
- PR #5: open, Draft and not merged.
- The development branch contains the portable Skills, Core adapters/tests, five Global Dossiers model manuals, Phase A/B/C documentation, Fern reference playbook, schemas, visual-spec bridges and reconciliation documents.
- The current branch is substantially ahead of `main`; do not merge as part of this audit.

The repository currently contains:
- one central `documentary-orchestrator` Skill and 21 specialist Skills;
- the five Global Dossiers model manuals and Flat Vector 2D module;
- a separate Fern reference playbook with explicit identity-pending status;
- Core handoff and phase adapters, Vox exporter, schemas and tests;
- Phase A operational documentation and templates;
- reference-study manifests/findings for Vox and iGeek;
- a derived DOCUMENTARY_INTELLIGENCE digest, not the complete source corpus.

## 5. Verified alignment with the first conversation

The following current repository rules align with the first conversation:
- one integrated user-facing production workflow with specialist Skills as internal modules;
- preserve the Core and continue verified components rather than indiscriminately restarting;
- exactly five Global Dossiers models, one locked per episode; Flat Vector 2D remains inside Mixed Media;
- Fern visual identity remains undefined; the Fern corpus is an editorial/narrative reference;
- no Text-to-Video under the approved workflow;
- Image-to-Video only from an approved still and only when useful; procedural, code-driven 2D, 2.5D, true 3D and selective generative-video methods remain valid alternatives;
- five-second maximum applies to each generative I2V segment;
- approved narration/audio remains immutable;
- Codex remains the later implementation/operator stage;
- Vox/iGeek/Fern are references for process learning, not projects to copy as the foundation.

## 6. Concrete defects found in the second/third-chat work

### 6.1 The pipeline integration test is not a complete end-to-end Skill test

`CORE/tests/test_pipeline_integration.py` is a useful synthetic contract test, but its principal A→B→C case:
- calls the A→B adapter;
- manually constructs much of the delivery ZIP and its CSVs;
- calls the Vox B→C validator and the Skill handoff validator;
- does not invoke the Visual Planning v2 adapter;
- does not invoke the Vox B→C exporter;
- does not run the exact Preflight/Execution Core source;
- does not execute the Markdown Skills or prove that an agent selects/runs them.

Therefore the original test did not satisfy the first conversation's requested integrated simulation by itself. A new test was added in commit `d83351ba4cfab9b960bc9c254e6cde99525d6f40`: `test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow`. It exercises the A→B adapter, the actual Visual Planning v2 adapter, the Vox B→C exporter, B→C extraction/validation, Skill handoff validation and Core handoff state in one synthetic fixture. It preserves and checks the WAV hash. This closes the adapter-level integration test gap only. The test still does **not** execute Markdown Skills in an LLM runtime. A separate manual Skill-by-Skill desk simulation has since been completed and recorded in `DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md`; it also produced a local synthetic package with valid PNGs, locally synthesized narration, measured timestamps, hashes and ZIP/media checks. That local package was not run through the Core exporter or external Preflight and was not rendered. Neither evidence layer calls external providers or validates a real episode.

### 6.2 Visual Intent Bridge source contradiction

The supplied pristine `FASE_C_EXECUTION_CORE_v0.1.0.zip` has SHA-256:

`febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.

Direct inspection of its original `CORE/visual_interpreter.py` confirms:
- native `visual_specs_dir` support exists;
- per-scene `composition_spec_path` / `visual_spec_path` resolution exists;
- layers and keyframes are handled;
- there is no first-class `visual_intent` object in the pristine source;
- there is no `text_overlays` array in the pristine source.

The supplied active `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` source is a distinct package. Its original `visual_interpreter.py` also has no `visual_intent` or `text_overlays` array, although its renderer supports limited layer and onscreen-text operations.

The repository's `apply_visual_intent_bridge.py` is a separate patch that adds semantic `visual_intent` preservation. The structured visual-spec bridge v1.4 explicitly requires v1.3 patch markers and refuses to run when they are absent. It is not a standalone patch for a pristine v0.1.0 or v1.0.2 installation.

Consequently, the statement in `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.3.0.md` that the pristine v0.1.0 source already includes Visual Intent Bridge v1.3 support is incorrect. A superseding correction report is required. Do not claim either patch is installed in the user's Windows Production System.

### 6.3 Evidence boundaries

A synthetic package reaching `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` is pre-render integration evidence only. It does not prove:
- Skill discovery/invocation by Codex or another agent;
- target Windows installation;
- Google Flow provider integration;
- a real episode export;
- model-specific renderer fidelity;
- animation, final mux, final MP4 or audiovisual QC.

## 7. Missing source knowledge and incomplete documentation

The repository has useful derived documentation, but the following are not yet complete:
1. Phase A source package: all ten top-level source documents, all 13 templates and the general A/B/C integration contract are now mirrored in their designated repository locations. The seven previously missing top-level documents were restored from the original `DOCUMENTARY_CHANNELS_FASE_A_v1.1.0.zip`. A subsequent independent SHA-256 comparison found that three of the previously existing mirrors (workflow, editorial intelligence rules and research/fact-check protocol) did not match their original ZIP entries; those three were also replaced with exact source contents. All 10/10 GitHub source-document contents now hash-match the original ZIP entries. See `PHASE_A/SOURCE_PACKAGE_MANIFEST_v1.1.0.md` for archive and per-document hashes.
2. DOCUMENTARY_INTELLIGENCE: the original 123,402,188-byte archive was recovered from the Library and its SHA-256 reverified as `daf56b3338a3137174d9a1418a313e0ef9c9265d73a4930821e14bebb011a4d2`. Its exact subtree contains 218 files / 4,794,783 bytes (140 TXT, 70 CSV, 8 GZ). A full per-file SHA-256 inventory (218 rows) is stored in the Library at `/DOCUMENTARY_CHANNELS/DOCUMENTARY_INTELLIGENCE_SOURCE_FILE_INVENTORY_v1.0.0.csv`, SHA-256 `c8825577aa180b203bd8a240c3beb19bc4b04a2cf4abd25e21c06a53242add2b`. The previous 210-file extraction omitted exactly eight FERN metadata sidecars; all eight are now included in the complete isolated verification extraction and inventory. The 218 original source files are still not mirrored into GitHub, in accordance with the protected-source rule. See `DOCUMENTARY_INTELLIGENCE/SOURCE_ARCHIVE_MANIFEST_v1.0.0.md`.
3. DOCUMENTARY_INTELLIGENCE content-level audit: completed and recorded in `DOCUMENTARY_INTELLIGENCE/CONTENT_AUDIT_v1.0.0.md`. It maps source areas, phase findings, limitations, source taxonomy differences and precedence against already-approved project decisions. The archive remains protected and is not mirrored into GitHub.
4. Global Dossiers visual manuals: source-grounded comparative audit completed in `VISUAL_MODELS/GLOBAL_DOSSIERS/REFERENCE_COMPARATIVE_AUDIT_v1.0.0.md`. All seven reference MP4s were sampled at five timepoints; the audit records per-model alignment, source workflow conflicts and limits. It does not claim full frame-by-frame or episode-render validation.
5. Vox/iGeek mechanism traceability: completed and recorded in `RESEARCH/REFERENCE_STUDIES/VOX_IGEEK_MECHANISM_TRACEABILITY_v1.0.0.md`. It maps source mechanisms to current Skills, schemas, contracts, adapters and tests; flags the extended asset-manifest contract gap, optional Style Key/through-line fields, missing audio-postproduction Skill and lack of agent-runtime/real-render validation.
6. Agent runtime discovery/invocation remains untested; the repository-level integrated synthetic adapter/exporter/handoff chain does not execute Markdown Skills in an LLM runtime.
7. The exact external Preflight v0.2.2 / Execution Core v0.1.0 probe is separately reported, not a recurring Core CI job.
8. The user's Windows Production System, GPU path, real rendering and audiovisual QC remain unverified.

## 8. Current CI evidence and limits

Last CI-tested Core code head: `319636c3d099e1767e6795837b37ed03621a6f3a`. The branch subsequently advanced through documentation/policy commits; fetch the live PR head before further work. PR #5 remains open, Draft and unmerged.

- Core Tests run **#658 / 46626345243** on Core code head `319636c3d099e1767e6795837b37ed03621a6f3a`: **106/106 tests passed on Windows and 106/106 on Ubuntu**, Python 3.12. This includes the integrated synthetic A→B → Visual Planning v2 → Vox exporter → B→C test and the new test-only rights gate.
- Agent Skills Validation run **#496 / 46626224616** on Skills head `cad6c54589baf34c20d23783e50a46f9a4b7a982`: all jobs passed. Results: 22 Skill packages; 0 authoring gaps; 63 references / 0 missing; structured visual-spec tests passed on Windows and Ubuntu; Phase B homologation audit passed.
- These runs include the clarified I2V-only approval gate and the permitted procedural 2D/2.5D/3D/hybrid motion paths. They validate repository code, static Skills and contracts only; they do not execute Skills in an agent runtime or prove a real episode/render.

These CI results validate repository code and static contracts only. They do not execute the Markdown Skills in Codex, test external providers, install patches on the user's Windows machine, render a real episode or establish audiovisual quality.

**Latest code validation:** Core Tests run [#739 / 46633221742](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46633221742) passed **153/153 on Windows and 153/153 on Ubuntu**. This includes the structured-sidecar orchestration candidate, immutable staging/source checks, complete index/mapping/hash verification, and legacy B→C compatibility without structured opt-in. Agent Skills Validation run [#545 / 46633221605](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46633221605) passed both visual-spec cross-platform jobs but failed the general homologation job on the v1.0.1 template check and a literal newline escape in a Markdown manual. Those two issues were corrected afterward; the workflow was updated to validate schema/template v1.0.1 and run on the architecture branch, but no confirming rerun is available yet.

## 9. Required continuation — do this in order

1. Fetch the live branch/PR state and read the Decision Ledger, this audit and `DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md`. The first conversation remains the sole historical authority.
2. Core Tests are green at 153/153 on Windows and Ubuntu. Rerun Agent Skills Validation after the two documented homologation fixes; do not proceed to final Skills sign-off until the general job passes.
3. Audit the new sidecar v1.0.1 contract and Phase B/Phase C Skill references. Every APPROVED_FOR_PHASE_C scene must carry an explicit non-placeholder `composition_type`; do not infer it from composition_id, model identity, visual method or prose.
4. Once CI is green, generate a new synthetic B→C ZIP through the orchestration candidate. Confirm that the input Phase B source is unchanged, the manifest/audit record the mapping path/hash, the Visual Handoff Index is COMPLETE, and each index hash matches the packaged per-scene spec.
5. Run that exact ZIP through the exact Preflight v0.2.2 and patched Execution Core v0.1.0 source packages. Inspect the actual Visual Interpreter and Composition Engine outputs for layers, camera, text overlays and keyframes. Keep `render_ready=false`; no renderer is part of this probe.
6. Keep the PowerShell wrapper unexecuted on the user's Windows machine until the user explicitly authorizes that local test. Do not claim Windows/GPU homologation.
7. After the exact-source probe, update the source-compatibility report, handoff, README and PR description with exact hashes, commits and test evidence. Keep PR #5 open and Draft; do not merge.
8. Do not start Codex or a production render until the user explicitly authorizes that transition.

## 10. Acceptance criteria

This reconciliation is complete only when:
- the first conversation is the explicit and only historical authority in all project-level instructions;
- second/third-chat claims are either verified, corrected, marked unapproved or removed;
- the FASE C source/patch compatibility report is internally consistent and matches the inspected source hashes;
- the integrated synthetic workflow has reproducible evidence and honest scope labels;
- source-document gaps and visual-reference audit gaps are accounted for;
- CI is green on the final branch head;
- PR #5 remains open and Draft unless the user explicitly authorizes a merge;
- the next-chat handoff identifies the exact next task, current commit, verified evidence and unresolved limits.

No real episode, Windows installation, renderer, final MP4 or audiovisual QC is claimed by this audit.
