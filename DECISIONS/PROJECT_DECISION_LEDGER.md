# DOCUMENTARY_CHANNELS — Project Decision Ledger

**Authority rule:** the complete first conversation is the sole historical source of approved project decisions. This ledger is subordinate only to explicit user corrections made in the current conversation.

## 1. Source hierarchy — mandatory

1. **Authoritative baseline:** `Texto colado(2).txt` — the complete first conversation (5,445 lines). Use its chronology, especially later user approvals and corrections, to determine the final state.
2. **`Texto colado(1).txt`:** a fragment of the first conversation. It is not a separate complete conversation and does not supersede the complete file.
3. **`Texto colado(3).txt`:** the second conversation/continuation. It is an **untrusted work log**, not a source of approved decisions. Its summaries, interpretations, user-message excerpts, implementation claims and test claims must not be accepted as authoritative merely because they appear there. Retain work only when independently supported by the first conversation and verified against repository code, original source packages and actual test evidence.
4. **Later assistant interpretations, including the third chat:** not authoritative when they conflict with the first conversation. Do not use them to rewrite the baseline.

If a decision appears only in the second conversation and is not supported by the first conversation, classify it as **UNAPPROVED / VERIFY**, not as a project rule. If a technical claim appears in the second conversation, verify it from source code or reproducible test evidence before retaining it.

## 2. The exact continuation point in the first conversation

The first conversation ends at lines 5,442–5,445 with this next task:

> Simulate a complete documentary production passing through several Skills, from an approved editorial package through visual planning and technical delivery. Perform this independently of Codex and external services.

The approved state at that point:
- The project was still working on the **FASE B — Laboratório Vox** specialization and completion of the integrated Skill architecture.
- The portable Skill packages had been authored and statically validated in the first conversation.
- The cross-Skill handoff contract and its first 12 synthetic tests had been implemented and validated in the first conversation's reported GitHub Actions run #82.
- The next task was broader end-to-end workflow coherence testing, not a new architecture proposal and not starting Codex.
- PR #5 was reported as open, Draft and unmerged. Verify live GitHub state before relying on that report.
- Codex had not yet started.
- Fern's visual identity had not been defined or approved.

This is the mandatory resumption point unless the user explicitly changes it.

## 3. Decisions approved in the first conversation

### 3.1 Rebuild intent and preservation of existing work

The early instruction to understand the previous systems and build the new Skill with its own architecture was later refined. In the first conversation, the user explicitly approved preserving the central Core and the already-developed A/B/C architecture rather than rewriting the Core from zero (see the later strategy discussion around lines 3,870–4,017 and 4,718–4,801).

Therefore:
- Do not discard the existing Core indiscriminately.
- Do not assume every old file or implementation is correct; audit it against the approved architecture.
- Reuse verified components, correct incompatible work and remove only demonstrably redundant or conflicting material.
- Study Fern, Vox, iGeek and other systems for their processes and mechanisms; do not copy their projects, codebases, provider dependencies or architectures as the foundation.

### 3.2 One integrated documentary factory

The user-facing system is one continuous production workflow, from initial idea to final reviewed MP4. FASE A, FASE B, FASE C and specialist Skills may be modular internally, but the user must not be forced to operate disconnected phase chats or manually coordinate routine handoffs.

A central orchestrator may route to specialist Skills internally. The user should make meaningful decisions and provide assets/audio where required, not manage internal technical routing.

### 3.3 Phase ownership

- **FASE A — Produção Editorial:** topic discovery, research, evidence, fact-checking, narrative, script, narration, SEO and editorial approval.
- **FASE B — Inteligência e Direção Visual:** interpret approved narration, apply the channel's own visual identity, plan scenes/assets/composition/motion/continuity and approve the visual handoff.
- **FASE C — Execução Técnica:** prepare assets, construct timeline, select compatible engines, compose, animate, render, assemble, mux and perform technical/audiovisual QC.
- Shared Core/contracts preserve state, traceability and handoffs without transferring editorial or visual authority downstream.

### 3.4 Global Dossiers visual catalog

Exactly five independent official models:
1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

FLAT VECTOR 2D is a module inside MIXED MEDIA MOTION GRAPHICS, not a sixth model. Select one model per episode and do not switch models mid-episode. Do not simplify the five identities into a generic Vox aesthetic.

### 3.5 Fern

Fern-TV's eight episodes are an editorial/narrative reference. The Fern channel's own visual identity remains undefined and unapproved. Do not inherit Global Dossiers models or treat source-derived Fern visual families as approved Fern styles.

### 3.6 Visual production methods

The first conversation explicitly rejected Text-to-Video (see early rules around lines 646 and 724). It later clarified that Image-to-Video is **not** the mandatory basis of every model or scene (lines 4,749–4,801).

The approved architecture must allow:
- Text-to-Image for still assets;
- Image-to-Video only from an explicitly approved base still, when needed;
- deterministic/procedural animation;
- code-driven 2D composition and motion;
- 2.5D/layered composition and parallax when genuine depth layers exist;
- true 3D using an appropriate engine;
- selective generative video where compatible with the approved workflow.

Do not require I2V for every scene. Do not use Text-to-Video under the current approved rule. The five-second maximum applies to each generative I2V segment, not to the length of the whole scene or documentary. Google Flow is a replaceable visual provider, not the system's architectural foundation.

### 3.7 Audio immutability

Approved narration/audio is immutable during visual planning and technical execution. Never cut, accelerate, stretch, shorten, reorder or replace it to fit images. Measure real audio and adapt visual timing to it.

### 3.8 Codex and implementation sequence

The architecture, knowledge, phase contracts, Skills, tool contracts and platform adapters are designed here and stored in GitHub. Codex is a later implementation/development and audiovisual experimentation environment, not the owner of the architecture. It must inspect and continue verified existing work rather than rewrite it blindly.

Heavy implementation and real audiovisual iteration—such as Remotion/2D, Blender/3D, provider integrations, rendering and visual QC—belong to the later execution stage after the specification and handoff are coherent.

### 3.9 References and knowledge extraction

Fern, Vox, iGeek, Topic Intelligence and other materials are study sources. Separate:
- source-derived observations;
- limitations of the reference;
- proposed adaptations;
- explicit user-approved project decisions;
- implementation and test evidence.

A mechanism observed in a reference is not automatically a project rule.

### 3.10 User journey and meaningful interventions

The integrated workflow should minimize routine approvals while preserving meaningful gates: choose topic/duration/model, approve the editorial script, generate/provide narration audio, generate/provide required visual assets, and review the final MP4. The exact intake and approval sequence must follow the first conversation's approved workflow and current phase contracts.

## 4. Second-conversation audit policy

The second conversation is not a source of truth. Its opening summary incorrectly described the project as still awaiting its architecture and repeated a "rebuild from zero" framing that had already been superseded in the first conversation. It also described I2V too narrowly as an exclusive production path, which conflicts with the first conversation's later clarification that procedural, 2D, 2.5D and 3D methods are valid alternatives.

The user corrected the second conversation's starting point there, but that correction does not make every later assistant claim or implementation automatically valid. The later work must be checked individually.

In particular, verify before accepting:
- the claimed end-to-end Skill/pipeline test coverage;
- the Vox B→C exporter and its relationship to the normative Vox v1.1.0 contract;
- the compatibility claims for Preflight v0.2.2 and Execution Core v0.1.0;
- Visual Intent Bridge and structured visual-spec patchers;
- the visual taxonomy and channel provenance fields;
- all CI totals, source hashes and claims about runtime behavior.

A passing synthetic test is evidence only for the tested code path and fixture. It is not evidence of Skill runtime selection, a real episode, target-Windows installation, animation, render or audiovisual quality.

## 5. Evidence and status vocabulary

Use these distinct states:
- **SOURCE-OBSERVED:** directly present in an inspected reference/source file.
- **USER-APPROVED:** explicitly approved in the first conversation or by a later explicit user correction.
- **PROPOSED:** a design suggestion not yet approved.
- **IMPLEMENTED:** present in the repository/source code.
- **TESTED-SYNTHETIC:** exercised with clearly labeled synthetic fixtures.
- **RUNTIME-VERIFIED:** executed in the intended agent/runtime or exact target source environment.
- **LOCAL-WINDOWS-VERIFIED:** tested on the user's actual Windows installation.
- **PRODUCTION-HOMOLOGATED:** completed with a real approved episode, render and audiovisual review.

Never promote one state to a stronger state without new evidence.

## 6. Conflict resolution

When files disagree:
1. Follow the complete first conversation's latest explicit user-approved decision.
2. Follow the phase authority and approved source contracts that the first conversation adopted.
3. Preserve source-derived reference facts without promoting them to project rules.
4. Treat second-chat and third-chat assistant claims as unverified until independently proven.
5. Record unresolved conflicts; do not silently invent a compromise.

No PR merge, destructive cleanup, production approval or claim of final render is implied by this ledger.


## 2026-12-01 — B→C synthetic-fixture and rights-clearance guard

**Status:** Implemented project-owned safeguard; does not amend the approved A/B/C contract v1.1.0 or modify user-owned FASE C source packages.

**Decision applied in the DOCUMENTARY_CHANNELS-owned Core:**
- A delivery classified as SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE is rejected by default at B→C intake.
- The explicit allow_synthetic_test_fixture=True override is permitted only in test code. Reports must retain synthetic_test_fixture=true and rights_clearance_gate_passed=false.
- Production intake rejects unresolved rights/provenance states, including UNKNOWN, PENDING, BLOCKED, UNVERIFIED, NOT_VERIFIED, NOT_CLEARED and TEST_ONLY.
- A missing source register is a hard intake error.
- The external Execution Core v0.1.0 Asset Registry's render_eligible result is not legal rights clearance and must not override the project-owned rights gate.

**Evidence:** The exact external Preflight v0.2.2 / Execution Core v0.1.0 source probe accepted a synthetic asset marked TEST_ONLY as render-eligible when manifest approval and hash-bound test approval were present. The overall external result remained COMPOSITION_PLAN_VALIDATED_NOT_RENDERED with render_ready=false because the adapter was a no-command synthetic capability declaration. The project-owned importer was strengthened to prevent this external status from being interpreted as production clearance.

**Validation:** Core Tests run #658 passed 106/106 on Windows and 106/106 on Ubuntu. The test-only override, unresolved-rights rejection and source-register requirement are covered by repository tests.

**Boundary:** This safeguard is an implementation-level intake policy. It does not claim that a real episode has been legally cleared, does not modify the external source ZIPs, and does not authorize a production render.


## 2026-12-01 — New-episode topic discovery and intake order

**Status:** Explicit user correction in the current project conversation; this decision supersedes older intake ordering or topic-category examples wherever they conflict.

For a new Global Dossiers episode, the mandatory sequence is:

1. Confirm the channel only if unclear.
2. Present exactly three topic suggestions, one from each approved editorial category.
3. Wait for the user's topic selection.
4. Ask the desired documentary runtime if it has not already been confirmed.
5. Present the five official Global Dossiers visual models and lock the user's selection.
6. Initialize the episode workspace and proceed to full research and editorial development.

The three approved discovery categories and their central questions are:

1. **Companies, financial investigations, products and consumption:** What hidden story behind a company, product, market or business reveals something surprising about money, power, behavior or trust?
2. **Technology, digital culture and platforms:** How did a technology, platform or digital community create an unexpected situation, reveal a consequential problem or change human behavior?
3. **Systems, infrastructure, institutions and social transformations:** What person, decision, institution or system explains a surprising real-world situation, and what forces produced it?

Each suggestion must be evaluated for narrative progression, investigative depth, evidence availability, visual explainability, discoverability and audience comprehension. The user chooses the topic. Do not start the full dossier, thesis or script before topic selection and runtime confirmation. If the user already supplies a topic, do not replace it or generate an unnecessary shortlist.

This intake correction changes only the new-episode discovery order and topic taxonomy. It does not change the three phase authorities, the five-model Global Dossiers catalog, audio immutability, channel separation or existing A/B/C contracts.
