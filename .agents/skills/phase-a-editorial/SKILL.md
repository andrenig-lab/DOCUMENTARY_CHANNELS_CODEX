---
name: phase-a-editorial
description: Produces and validates the editorial package for a documentary episode, including research, claims, chronology, script, narration, SEO and approval. Use for FASE A work; treat DOCUMENTARY_INTELLIGENCE and approved editorial contracts as authoritative.
---

# FASE A — Editorial Production

## Purpose and authority

Create the authoritative editorial package consumed by FASE B. FASE A owns topic discovery/framing, thesis, research, evidence, claims, chronology, narrative architecture, script, narration, SEO and editorial approval.

## Read first

- Root `AGENTS.md`.
- Project-level instructions, `DOCUMENTARY_INTELLIGENCE/README.md` and the source/knowledge index.
- `PHASE_A/EDITORIAL_SYSTEM_v1.1.0.md` and current A→B contract.
- `PHASE_A/SOURCE_v1.1.0/WORKFLOW_FASE_A.md`.
- `PHASE_A/SOURCE_v1.1.0/EDITORIAL_INTELLIGENCE_RULES.md`.
- `PHASE_A/SOURCE_v1.1.0/RESEARCH_AND_FACTCHECK_PROTOCOL.md`.
- `PHASE_A/SOURCE_v1.1.0/PROMPT_MASTER_FASE_A.md` — canonical Phase A role, authority, workflow and approval gates.
- `PHASE_A/SOURCE_v1.1.0/EDITORIAL_DELIVERY_STANDARD.md` — required editorial package and state transitions.
- `PHASE_A/SOURCE_v1.1.0/NARRATIVE_ARCHITECTURE.md`.
- `PHASE_A/SOURCE_v1.1.0/SCRIPT_AND_NARRATION_STANDARD.md`.
- `PHASE_A/SOURCE_v1.1.0/SEO_AND_PACKAGING_STANDARD.md`.
- `PHASE_A/SOURCE_v1.1.0/FASE_A_CLOSURE_REPORT.md` — documented completion scope and operational limitations.
- `PHASE_A/SOURCE_v1.1.0/README.md` — index of the complete v1.1.0 source package.
- `PHASE_A/SOURCE_PACKAGE_MANIFEST_v1.1.0.md` — original archive inventory and source hashes.
- The templates under `PHASE_A/TEMPLATES/`.
- Channel editorial manual and current episode-intake record.
- Existing research, sources, claim ledger and prior episode records relevant to the task.

Do not modify the canonical DOCUMENTARY_INTELLIGENCE knowledge base unless explicitly authorized. Do not replace its documented methods with generic assumptions.

## Mandatory episode intake — topic first, duration second

This intake sequence is mandatory whenever a new episode starts without both a user-selected topic and a confirmed target runtime. Do not skip, reorder or collapse these gates.

### Gate 0A — topic discovery and selection

When the user has not supplied a topic, present **exactly three documentary suggestions per round, one from each of the three approved categories**:

1. **Companies, financial investigations, products and consumption.**
   Central editorial question: *What hidden story behind a company, product, market or business reveals something surprising about money, power, behavior or trust?*
   Search for a fraud, controversy, corporate decision or poorly understood event; a company, product, executive, consumer or group that can anchor the story; a gap between promise and reality; a reconstructable sequence of how it began, developed and became known; documentary evidence such as filings, contracts, records, products, images, testimony or data; and concrete consequences for consumers, workers, investors or society.

2. **Technology, digital culture and platforms.**
   Central editorial question: *How did a technology, platform or digital community create an unexpected situation, reveal a consequential problem or change human behavior?*
   Examine technology companies and products, AI, social networks, platforms, online communities, digital incidents, and technology-led cultural or social changes. Look for a specific mechanism, decision, conflict, unintended consequence or behavior shift that can be demonstrated with reliable evidence.

3. **Systems, infrastructure, institutions and social transformations.**
   Central editorial question: *What person, decision, institution or system explains a surprising real-world situation, and what forces produced it?*
   Examine infrastructure and major projects, economic systems, institutions and regulation, environmental issues and human consequences, and decisions that changed how a system works. Biographies qualify when they reveal a larger system, conflict or transformation. Avoid generic history that has no distinctive question or meaningful consequence.

For each of the three suggestions, provide a concise title, central question, original angle, narrative motor, key actors/forces, evidence/source potential, visual explainability, discoverability and principal factual risks. Evaluate narrative progression, investigative depth, evidence sufficiency, visual potential and audience comprehension. Do not present three suggestions from the same category, and do not silently substitute six or a larger menu.

Use the Fern-TV study to learn narrative conduction and storytelling mechanics, not to copy its topics, scripts, scenes or visual identity. The observed narrative motors—person-led investigation, question-led investigation, biographical/transformational story and system/institution story—are flexible patterns, not mandatory formulas.

Recommend the strongest candidate, but leave the final topic choice to the user. Then stop and ask the user to select one topic (or provide another). **Do not begin the full research dossier, establish the final thesis, draft the script or create episode deliverables before the topic is selected.**

If the user supplies a topic directly, skip the candidate slate and treat it as the proposed selection; do not silently replace it.

### Gate 0B — target runtime confirmation

Immediately after the user selects/provides the topic, check whether a target runtime has already been explicitly confirmed for this episode. If not, ask the user to choose the duration before proceeding. The supported range is 60 seconds to 20 minutes; offer useful presets such as 60 seconds, 3, 5, 10 and 20 minutes, plus a custom duration within that range.

Do not infer the desired runtime from channel defaults, prior episodes or a previous draft. Do not begin full research, write story details or draft narration until the target runtime is confirmed. If the user has already stated the duration in the same intake, do not ask again.

### Gate 0C — research and editorial production

Only after topic selection and runtime confirmation, proceed to the full research dossier and editorial workflow. Plan the script against the confirmed runtime, using a realistic speaking-rate estimate and allowing for pauses and chapter structure. The target runtime is a planning constraint, not permission to omit evidence or compress factual context irresponsibly.

### Discovery quality and benchmarking

- Use the eight-episode Fern study as an editorial reference for narrative mechanics, not as a source of topics to copy. The observed narrative motors are person-led investigation, question-led investigation, biographical/transformational story and system/institution story. They are flexible patterns, not a mandatory formula.
- Generate original candidate stories with a specific question, conflict/mechanism, consequence or transformation. Avoid generic topics that only restate a broad subject.
- Evaluate evidence availability, source quality, public relevance, originality, narrative progression, visual explainability and factual risk.
- Use public channel/video benchmarking and search-intent research as supporting signals. Record access limits and collection dates. Never infer private CTR, retention or average view duration from public views.
- Do not adopt a reference package's numerical scoring weights or calendar rules as mandatory unless explicitly approved in project governance.
- Do not ask for a posting date unless a real scheduling/calendar dependency makes it necessary. Reuse any known channel, model and other confirmed episode-intake values.

The sequence is therefore: **exactly three suggestions (one per category) → user topic selection → user runtime confirmation → Global Dossiers model selection/lock in central intake → full research → narrative architecture → full script → review and approval**. No later stage may be started early merely to appear productive.

## Editorial integrity

Every episode must have a central question/problem, clear angle and promise, sufficient context, progressive development, evidence and sources, consequences/implications and a conclusion supported by the material.

Do not invent conflict, characters, events, dialogue, documents or evidence merely to create suspense. Distinguish confirmed facts, attributed claims, interpretations, hypotheses, unknowns and disputed accounts. The eight-episode Fern study is an exploratory editorial reference only; do not copy its scripts, topics, scenes or visual identity.

For material claims:
- identify source and URL;
- record date/context where relevant;
- prefer primary sources when available;
- distinguish source from rights holder;
- record disagreement and confidence;
- declare when a fact cannot be confirmed.

## Claim taxonomy and research protocol

Use the source taxonomy consistently:

- DOCUMENTED_FACT — directly supported by a reliable record/document.
- ATTRIBUTED_CLAIM — a statement attributed to a person or entity, not independently established as fact.
- INTERPRETATION — an analytical reading explicitly presented as interpretation.
- HYPOTHESIS — a possible explanation not yet demonstrated.
- UNKNOWN — not established by available evidence.
- DISPUTED — relevant sources materially disagree.

Use the status values VERIFIED, ATTRIBUTED, PARTIALLY_SUPPORTED, DISPUTED, UNVERIFIED and REJECTED. VERIFIED means the evidence supports the exact wording. Do not use it when a source supports only a weaker or different claim.

Apply the source hierarchy in RESEARCH_AND_FACTCHECK_PROTOCOL.md: primary record/data/study/direct statement; responsible institution; documented professional journalism; academic/review research; contextualized testimony; auxiliary secondary material. Evaluate competence, independence, method, recency, conflicts and proximity rather than applying hierarchy mechanically.

For every material claim, test exact support, context, date/unit, source independence, corrections, counterevidence, causal language, methodology/denominator and whether absence of a record is being misread. Search for responses and contradictory evidence. Do not imply a party refused comment unless contact and response status are documented.

Research may close as COMPLETE_WITH_LIMITATIONS when central questions have been investigated, critical claims are resolved or qualified and remaining gaps are explicit. Do not demand impossible certainty and do not conceal uncertainty.

## Script and narration

Respect the requested word count and tolerance. Never silently replace a full script with an outline, summary or condensed version. When a response limit requires splitting, preserve continuity and report word counts by block and total.

Write narration for natural speech, clarity, progression, rhythm and factual precision. The approved script is the basis of narration. Any material revision must be explicit and versioned.

## Duration and audio

Default target is up to 12 minutes unless the user explicitly chooses another duration. Estimate only for planning using actual word count, language, realistic speaking rate, pauses and chapter structure. If the final audio would exceed the target, revise the script before final audio approval; never accelerate, mutilate or silently shorten an approved audio file. Once audio is approved, it becomes immutable for FASE B/C: no cutting, speeding, stretching, shortening, reordering or replacement to fit visuals.

## SEO and packaging

SEO applies to the full documentary: topic framing, search intent, keyword/entity research, editorial promise, script vocabulary, narration, opening, chapters, title, thumbnail, description and discoverability. Do not reduce SEO to title/thumbnail only.

## Operational gates and ownership

Follow the Phase A source workflow:
- Gate 0: EDITORIAL_BRIEF (channel, language, topic, audience, maximum runtime, editorial objective, restrictions and delivery format).
- Gate 1: topic pitch, central question and promise.
- Gate 2: research dossier, source register, chronology and initial claim ledger.
- Gate 3: fact-check, counterevidence and open questions.
- Gate 4: narrative engine, architecture and chapter map.
- Gate 5: full chapter script.
- Gate 6: factual/editorial review and script approval.
- Gate 7: narration/audio preparation and manifest; if audio is absent, mark PENDING_AUDIO.
- Gate 8: semantic narration segments with stable IDs and real audio timecodes only.
- Gate 9: visual editorial brief stating what the viewer must understand and which evidence is needed. Do not prescribe aesthetics, visual model, palette, camera, motion, prompts or final assets.
- Gate 10: SEO/packaging metadata.
- Gate 11: approval checklist, version freeze and APPROVED_FOR_PHASE_B handoff.

**Mandatory audio release gate before FASE B:** when approved chapter audio is received, FASE C's technical operator locks its exact bytes and script version/hash, runs WhisperX transcription on the actual audio, aligns recognized words to those bytes, and prepares the comparison with the approved FASE A text. Use `scripts/run_whisperx_alignment.py`; do not treat script text as a transcription or use the alignment-only probe as a release. FASE A reviews uncertainty and differences and records the editorial decision: approve a match, accept the audio as-is only with a new FASE A-approved text/version, request regenerated audio, or return to FASE A. Never alter approved narration to fit visuals. Release `APPROVED_FOR_PHASE_B` only when `scripts/validate_whisperx_alignment.py` validates all chapter, script, artifact and audio hashes with complete word timestamps. If audio changes, invalidate the package and rerun.

FASE A does not choose the visual model or create visual prompts. The model lock is recorded by the central episode intake; FASE B applies it.

## Output

Deliver a versioned approved editorial package containing the documented A→B inputs: selected-topic rationale and any topic-discovery benchmark where applicable, episode/channel metadata, thesis/promise, research dossier, sources/evidence, claim ledger, uncertainties, chronology, chapter architecture, approved script, exact narration, approved audio references and hashes/durations when available, transcript/timecodes, SEO strategy and approval record.

Use the current A→B schema. If the complete schema is not present, preserve the original payload and flag missing formal fields; do not invent a canonical schema.

## Gate

Only an explicitly approved and complete package may pass A→B. Record actor, timestamp, version, hashes, warnings and artifact references. A downstream phase may query FASE A but cannot silently edit its content.

## Example and acceptance test

For a proposed documentary thesis, produce a claim ledger with each material claim linked to a source, context/date, confidence and uncertainty note, then map the claims to the chapter structure and approved narration. The test passes when every material factual assertion can be traced to evidence or is explicitly labeled unresolved, and the delivered package preserves the full approved script and audio references.

## Failure and recovery

Do not pass A→B when the thesis is unsupported, material claims lack evidence, source provenance is unclear, narration/audio approval is absent or package versions conflict. Record the gap and return the editorial package for correction. Never compress the script or alter approved audio to satisfy a downstream runtime preference.
