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

Therefore it does not, by itself, satisfy the first conversation's requested full integrated simulation. Separate exporter/runtime tests may prove additional parts, but the entire chain has not yet been demonstrated by one traceable integrated test. Do not label the current test as full Skill runtime or complete end-to-end production.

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
1. Phase A source package: the 13 templates and general A/B/C contract are present; three of the ten top-level source standards are restored separately. Seven original top-level Phase A source documents still need exact restoration or a documented decision that they are intentionally represented by the consolidated operational spec.
2. DOCUMENTARY_INTELLIGENCE: only README/digest/index-level material is in the repository. The full 218-file analytical source subtree is not mirrored. The digest must not be described as the complete knowledge base.
3. Global Dossiers visual manuals: five manuals and composition atlases exist, but comparative validation against every original prompt/reference video remains pending.
4. Vox/iGeek reference study: process findings and manifests exist; every source-derived mechanism still needs traceable mapping to its owning Skill/contract and an adoption status.
5. The full integrated Skill workflow test requested at the end of the first conversation remains incomplete as a single demonstrable chain.
6. Agent runtime discovery/invocation remains untested.
7. The user's Windows Production System, GPU path, real rendering and audiovisual QC remain unverified.

## 8. Current CI evidence and limits

At the inspected branch head `a19b9d9b7977217fd192fcda9827185619a5a54c`, GitHub Actions Agent Skills Validation run #402 completed successfully. This validates the static repository workflow on that commit. The prior Core test evidence recorded in the repository is tied to its own code commit; do not imply that a documentation-only head re-ran every Core test unless a matching run exists.

After the decision-ledger correction, new CI must be checked for the updated branch head before reporting the audit as CI-validated.

## 9. Required continuation — do this in order

1. Finish the source-of-truth reconciliation and correct the Visual Intent Bridge v1.3/v1.4 contradiction. Do not install patches on the user's Windows machine.
2. Complete the integrated synthetic workflow requested by the first conversation: approved A→B package → Visual Planning v2 adapter → approved visual plan → Vox B→C exporter → actual Preflight v0.2.2 → actual Execution Core v0.1.0 through composition-plan validation. Use valid synthetic WAV/media fixtures, preserve hashes and mark every fixture synthetic. Record exactly which Skill-routing/contract steps are simulated and which are not.
3. Keep the existing partial `test_pipeline_integration.py` but label its scope accurately; add the missing adapter/exporter/runtime stages rather than claiming the existing test already covers them.
4. Restore or explicitly account for the seven missing Phase A source documents.
5. Complete the Documentary Intelligence inventory/digest with source hashes and an exact list of included/excluded files; do not silently replace the original knowledge base.
6. Finish comparative audit of the five Global Dossiers model manuals against the source prompts/videos.
7. Reconcile README links, version references, contracts and test evidence.
8. Only after these items are complete, prepare the final handoff to Codex. Do not start Codex now.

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
