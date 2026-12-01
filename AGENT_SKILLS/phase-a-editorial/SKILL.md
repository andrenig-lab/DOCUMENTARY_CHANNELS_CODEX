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

## Topic discovery — new episodes

When the orchestrator starts a new episode without a user-supplied topic, conduct topic discovery before the full dossier.

- Use the eight-episode Fern study as an editorial reference for narrative mechanics, not as a source of topics to copy. The observed narrative motors are person-led investigation, question-led investigation, biographical/transformational story and system/institution story. They are flexible patterns, not a mandatory formula.
- Generate original candidate stories with a specific question, conflict/mechanism, consequence or transformation. Avoid generic topics that only restate a broad subject.
- Evaluate evidence availability, source quality, public relevance, originality, narrative progression, visual explainability and factual risk.
- Use public channel/video benchmarking and search-intent research as supporting signals. Record access limits and collection dates. Never infer private CTR, retention or average view duration from public views.
- Internally explore a broader candidate pool and present a concise shortlist, normally the three strongest, with the central question, original angle, narrative motor, evidence potential, visual potential and key factual risk. Recommend one; the user chooses.
- Do not adopt a reference package's numerical scoring weights or calendar rules as mandatory unless explicitly approved in project governance.
- Do not ask for a posting date unless a real scheduling/calendar dependency makes it necessary. Reuse any known duration, channel, model and topic choice from the orchestrator.

After the user selects a topic, continue into full research and editorial production. Do not ask for repeated intermediate approvals beyond the meaningful topic and script approval gates.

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
