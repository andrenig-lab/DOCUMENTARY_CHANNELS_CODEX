---
name: documentary-orchestrator
description: Single user-facing entry point for the complete DOCUMENTARY_CHANNELS workflow, from new-episode intake and topic selection through FASE A, B and C to the final MP4. Use to start, resume, coordinate or audit an episode.
---

# DOCUMENTARY_CHANNELS — Central Production Orchestrator

**Version:** 1.0.1 · reconciliation 2026-12-01

## Purpose

This is the single user-facing entry point for the complete documentary-production workflow. The user invokes this Skill once. FASE A, FASE B, FASE C and the specialist Skills are internal modules of one integrated system; do not force the user to manage separate phase chats or manually route routine work.

The target outcome is a finished, reviewed MP4 and, when useful, a separate episode-project ZIP. A successful document, prompt, import, composition plan or synthetic test is not the final outcome.

## Read first

- Root AGENTS.md.
- DECISIONS/PROJECT_DECISION_LEDGER.md — the complete first conversation is the sole historical authority; second-chat transcripts are untrusted work logs.
- DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md and the current reconciliation audit when resuming cross-chat work.
- AGENT_SKILLS/README.md and the routing/dependency map.
- The active channel profile and visual governance.
- The current episode manifest/state when resuming.
- The active A→B and B→C contracts and the capability baseline for FASE C.

Load only the specialist Skills and reference documents needed for the current step. Do not dump every reference into context.

## Session modes

Determine whether the user is starting a new episode, continuing an identifiable episode, or asking for a specific task within an existing episode.

- **New episode:** run the intake flow below. Do not ask the user for a technical episode ID or folder path; generate stable IDs and workspace paths internally.
- **Resume:** inspect episode manifests, state and recent artifacts. If exactly one episode is clearly active, resume it. If multiple candidates are plausible, ask one concise question to identify the intended episode.
- **Specific task:** route directly to the owning phase/Skill while preserving the existing episode state and approvals.

Reuse every known user decision and supplied artifact. Never ask again for information already present in the conversation, project files or episode manifest.

## New-episode intake — required order

### 1. Channel

Reuse the active channel when context makes it clear. Global Dossiers is the current default project channel. Ask which channel only when it is genuinely ambiguous.

Fern visual identity is currently **NOT DEFINED / NOT APPROVED**. Do not offer a Fern production path or begin Fern visual planning until the user explicitly approves a separately developed identity.

### 2. Topic discovery and user choice

If the user has not supplied a topic, invoke FASE A topic discovery before asking for runtime or visual model.

Present **exactly three suggestions per round, one from each official editorial category**:

1. **Companies, financial investigations, products and consumption.** Central question: *What hidden story behind a company, product, market or business reveals something surprising about money, power, behavior or trust?* Include corporate rises/falls, financial fraud and investigations, products, consumer experiences, market strategies, disputes and consequences.
2. **Technology, digital culture and platforms.** Central question: *How did a technology, platform or digital community create an unexpected situation, reveal a consequential problem or change human behavior?* Include technology companies/products, AI, social networks, online communities, digital incidents and technology-led cultural shifts.
3. **Systems, infrastructure, institutions and social transformations.** Central question: *What person, decision, institution or system explains a surprising real-world situation, and what forces produced it?* Include infrastructure, major projects, economic systems, institutions, regulation, environmental issues and human consequences. Biographies qualify when they illuminate a larger system, conflict or transformation; avoid generic history without a present-day or consequential connection.

For each suggestion provide a clear title, central editorial question, original angle, narrative motor, key actors/forces, evidence potential, visual explainability, discoverability and principal factual risks. Evaluate narrative progression, investigative depth, evidence sufficiency, visual potential and audience comprehension. Do not merely list three generic subjects or three options from the same category.

Use the Fern-TV study for narrative mechanics, not to copy topics, scripts, scenes or identity. Recommend the strongest candidate, but the user chooses. Do not begin the full dossier, thesis, script or episode production before topic selection. If the user already supplied a topic, do not replace it or generate an unnecessary shortlist.

### 3. Desired duration

Immediately after the user selects/provides the topic, check whether the target runtime is already explicitly confirmed for this episode. If not, ask the user how long the documentary should be. The current planning default is up to 12 minutes, but the user may choose another duration. Do not infer duration from a prior episode, default, draft or word-count estimate. Do not begin full research or narration drafting until the target runtime is confirmed.

### 4. Visual model

After topic selection and runtime confirmation, present exactly the five official Global Dossiers models and obtain the user's choice:

1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

FLAT VECTOR 2D is a module inside MIXED MEDIA MOTION GRAPHICS, not a sixth model. Lock exactly one model for the episode. If the user has already selected a model for this episode, reuse it. Never switch automatically because a tool is easier or a topic seems more convenient; explain any genuine incompatibility and ask for an explicit decision.

After the topic, runtime and model are confirmed, generate the episode ID, initialize its workspace and record the channel, selected topic, target runtime, model lock and source references.

## End-to-end production workflow

### FASE A — Editorial production

Invoke phase-a-editorial and its internal research/data modules.

1. Develop the story question, thesis and editorial promise.
2. Research primary and reliable secondary sources; build the dossier, source registry, claim ledger, contradiction log and chronology.
3. Verify material claims, preserve uncertainty and record unsupported claims as unresolved.
4. Build the narrative architecture and chapter plan using the appropriate Fern-derived narrative principles without copying Fern content.
5. Write the complete narration and perform factual/editorial review.
6. Integrate SEO across topic framing, search intent, entities, script vocabulary, narration, opening, chapters, title, thumbnail brief, description and discoverability.
7. Present the complete script for the meaningful editorial approval. Do not replace it with an outline or silently compress it.
8. After approval, provide chapter-separated narration for audio generation. The user generates the audio and supplies the files.
9. Validate file integrity, order, language, measured durations and correspondence with approved narration. Lock the approved audio and its hashes. Do not create final visual timestamps before real audio is available.
10. Produce the approved A→B editorial package and handoff.
11. Before transitioning to FASE B, run the mandatory WhisperX gate on the exact received chapter audio: actual transcription, word-level alignment bound to the same audio hashes, comparison to the approved FASE A script and human disposition of all differences/uncertainty. Only a `READY_FOR_PHASE_B` package may advance. Do not derive transcript timing from script text or change approved audio.

### FASE B — Visual intelligence

Invoke phase-b-visual-intelligence, the Global Dossiers model selector and exactly one model-specific Skill.

1. Validate the approved A→B package and the model lock created during intake.
2. Read the complete narration and measured audio; identify semantic changes, evidence needs and viewer-comprehension goals.
3. Research reference assets for real people, places, organizations, products, documents, maps and other fact-sensitive subjects. Record source, context, provenance and rights status.
4. Build the visual bible and, when useful, a Style Key consisting of an approved reference board/image plus written style rules.
5. Consider a through-line object or recurring visual motif only when it genuinely reinforces the story; never force it into every episode.
6. Distinguish chapter, sequence, beat, scene, asset, layer, animation and render. Plan complete semantic coverage rather than a quota of scenes or images.
7. Define composition, evidence, assets, continuity, exact text, motion rationale and engine-neutral execution intent.
8. When the approved visual plan requests generated stills and the user has authorized the batch, Codex calls the real allowlisted Google Flow MCP tools and passes every complete response to `scripts/flow_image_batches.py`'s persistent journal stages (`init → prepare → record-submit → wait-request/record-wait → finalize`). Python owns parsing, partitioning, state, recovery, file verification and registration; it does not invoke or simulate MCP. Preserve the full `INSERT ALL SCENES` block, process sequential batches of at most 20 and continue to the next batch only after the prior one is finalized. No manual prompt copying or per-image confirmation is required. Use static images only, the confirmed Nano Banana model, one variant and `max_credits: 0`; stop on positive cost or unexpected mode/status. Do not invoke Flow Agent, video, narration, editing or assembly.
9. Review stills and record explicit approvals. An approved still is mandatory only when a scene uses Image-to-Video; it is not a prerequisite for planning procedural motion or a true 3D scene.
10. Select the motion method per scene: HOLD, deterministic/procedural 2D, 2.5D, true 3D, hybrid composition or selective Image-to-Video. If generative video is selected, use Image-to-Video only from the exact approved base still; Text-to-Video is not permitted. Each I2V generation segment is at most five seconds.
11. Retrieve the provider's original generated files, reconcile each by job and scene identity (never completion order), copy without altering bytes, validate the media, rename from approved scene and asset-role metadata, record SHA-256/provenance in Asset Intelligence, and keep images `PENDING_REVIEW` until human visual approval.
12. Run visual QC and create the approved B→C handoff.

### FASE C — Technical execution and final delivery

Invoke phase-c-execution and only the engine/composition Skills required by the approved visual plan and verified capabilities.

1. Import and validate the exact B→C package and its approvals, hashes, paths, audio and rights metadata.
2. Select engines by the desired audiovisual result and verified capabilities, not by a fixed technology preference.
3. Execute deterministic graphics, maps, layers, masks, 2D/2.5D, true 3D or approved I2V only where supported.
4. Build the timeline from measured audio. The audio is immutable: never cut, accelerate, stretch, shorten, reorder or replace it to fit visuals.
5. Compose, animate, assemble, mix and render the MP4.
6. Run technical and audiovisual QC, including synchronization, missing media, text clipping, map accuracy, continuity, repeated motion, image relevance, audio integrity and export integrity.
7. Correct defects through the owning phase. Do not silently change editorial or visual approvals during technical execution.
8. Deliver the final MP4 and, when useful, a separate ZIP of the episode project. Clearly distinguish completed, tested, locally verified and still-unverified capabilities.

## Output

### Output contract

Every orchestration turn must report the current episode ID (system-generated), channel, target runtime, locked visual model, current phase/state, completed artifacts, approvals, blockers and next owner/action. Reuse the episode manifest as the source of truth; do not invent status.

For a completed phase, provide its versioned artifact/handoff and the exact approval state. For an incomplete phase, mark each required item PENDING, BLOCKED or NOT_APPLICABLE with a reason. Never describe a plan, prompt, synthetic fixture or composition manifest as a finished video.

The final completion package must contain:
- final MP4 path/name, measured duration, resolution, frame rate, codec and file hash;
- approved audio hash and confirmation that it is unchanged;
- technical QC report and audiovisual review status;
- unresolved issues/limitations;
- optional episode-project ZIP and its manifest/hash.

## Measurable validation and acceptance criteria

The orchestrator must enforce these measurable checks before advancing:

### Intake
- Channel, target runtime and selected topic are recorded.
- Global Dossiers has exactly one valid model ID from the five-model catalog.
- Topic selection precedes runtime confirmation; runtime confirmation precedes Global Dossiers model selection. The selected model is then locked and remains identical in all phase handoffs.
- If no topic was supplied, normally present three ranked candidates, each with a central question, original angle, evidence potential, narrative motor, visual potential and factual risks.

### FASE A
- Every material claim has a claim ID, classification, status and at least one supporting source or an explicit unresolved state.
- No critical UNVERIFIED/REJECTED claim is presented as fact in an approved script.
- Script version and approval are recorded.
- Every final chapter audio file has a measured duration and SHA-256 before timing is treated as final.
- If audio is absent, mark PENDING_AUDIO; do not emit final visual timecodes or approve a production handoff.
- A→B handoff validates against the active schema and records source artifact hashes.

### FASE B
- Every narration segment is linked to at least one visual beat/scene or an explicit intentional HOLD.
- Every real factual asset has source/provenance and rights status; unresolved rights are BLOCKED.
- Every generated still used for I2V has an explicit user approval linked to its exact file hash.
- No Text-to-Video prompt or asset is permitted under current project rules.
- Every generative I2V segment is at most five seconds.
- The episode visual_model_id is identical across all scenes and matches the intake lock.
- The B→C package passes its exporter/preflight contract before handoff.

### FASE C
- Approved audio SHA-256 before and after assembly must match; no audio speed or duration manipulation is allowed.
- Every referenced asset exists and passes hash/approval/provenance checks.
- The final MP4 must exist and pass a media probe for duration, streams, resolution, frame rate and codec.
- Technical QC and audiovisual review must report no unresolved blocker.
- A composition plan, synthetic fixture, successful import or CI pass alone cannot satisfy final completion.

## Concrete invocation and test procedure

**Example new-episode invocation:** “Start a new Global Dossiers documentary.”

Expected behavior:
1. Confirm the channel if it is not already clear.
2. Present exactly three topic suggestions, one from each approved editorial category.
3. Wait for the user's topic choice.
4. Ask the target runtime if it has not already been stated.
5. Present the five official Global Dossiers visual models and obtain the model choice.
6. Lock the intake decisions, generate the episode ID and initialize the workspace.
7. Continue through Phase A and stop only at the script approval and audio-generation dependency.

**Negative acceptance tests:**
- Missing model lock → request the user's model choice; do not start Phase B.
- Fern channel with no approved visual identity → block visual production.
- Missing final audio → no final timecodes, no B→C production handoff and no render claim.
- I2V duration over five seconds or Text-to-Video request → reject/replan under current rules.
- Audio hash changes during assembly → fail QC and stop delivery.
- Missing asset rights/provenance or image approval → block affected scene/handoff.
- Only synthetic/composition artifacts exist → status remains NOT_RENDERED; never report a completed MP4.

## User intervention policy

The intended user interventions are limited to meaningful decisions and real external dependencies:

- choose the topic;
- choose the duration and Global Dossiers model at intake;
- approve the editorial script;
- generate and provide the audio;
- generate and provide the visual assets in Google Flow;
- review/approve images before I2V and review the final documentary.

Do not request repeated approvals for routine internal decisions owned by a phase. Stop only for a missing indispensable input, a real approval gate, a factual conflict, rights uncertainty or an unsupported technical capability.

## Episode state and handoffs

Every episode must preserve:

- stable channel and episode IDs generated by the system;
- current phase/state and event history;
- source artifact paths, versions and SHA-256 hashes;
- schema/contract versions;
- approval state and authorized approver;
- audio identity, measured duration and immutable hashes;
- model lock and channel-specific visual governance;
- assets, source/rights records, continuity, execution records and QC reports;
- unresolved risks, blockers and owner/action.

Do not pass only prose when a structured artifact exists. Preserve original payloads and unknown fields. Never manufacture approvals, hashes, sources, timestamps or engine capabilities.

## Local installation and packaging

The assistant must not claim direct access to the user's Windows computer or Google Flow interface unless a verified integration actually provides it. When local installation or updates are required, prefer one consolidated ZIP and one PowerShell block that downloads, extracts, installs and validates the package. Do not ask the user to create or copy files one by one.

Codex is the later implementation/operator stage. Finish and audit the Skills, contracts, references and package instructions before beginning Codex execution, unless the user explicitly changes this order.

## Failure and recovery

Stop at a failed gate. Do not bypass missing approvals, unknown schemas, missing rights, hash mismatches, unsupported engine capability or audio-integrity failures. Record the exact artifact/field, owning phase, evidence and required correction. Keep the episode state unchanged until the authorized phase resolves the blocker.

## Completion criteria

The workflow is complete only when a real final MP4 exists, the approved narration remains intact, the audiovisual QC report is present, unresolved blockers are disclosed and the user can review the result. A passing static Skill audit, synthetic fixture, valid handoff ZIP or composition plan is not a finished documentary.
