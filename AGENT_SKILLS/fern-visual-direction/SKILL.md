---
name: fern-visual-direction
description: Directs FASE B visual planning for Fern Channel using its studied documentary corpus and episode-specific visual language. Use only for Fern episodes; do not apply Global Dossiers visual models or assume one universal Fern style.
---

# Fern Channel — Visual Direction

## Status gate

**Visual identity not defined / not approved.** This Skill is not authorized to direct a Fern production episode. The four functional families in the knowledge-transfer playbook are source-derived observations only. Until the user approves a separate Fern visual identity, this Skill may perform reference analysis and inventory only; it must not create an episode visual bible, style key, prompts, model lock, or B→C handoff.

## Purpose

Apply the knowledge-transfer playbook built from the study of eight Fern episodes. The task is incremental application and monitoring, not restarting the reverse engineering of the eight-episode corpus.

## Read first

- Root `AGENTS.md`.
- The canonical extracted reference playbook files in `CHANNELS/FERN/REFERENCE_PLAYBOOK/`:
  - `CHANNELS/FERN/REFERENCE_PLAYBOOK/README.md`;
  - `CHANNELS/FERN/REFERENCE_PLAYBOOK/02_DIRECAO_VISUAL_E_LINGUAGEM.md`;
  - `CHANNELS/FERN/REFERENCE_PLAYBOOK/03_CENA_E_RITMO_EVIDENCIA.md`;
  - `CHANNELS/FERN/REFERENCE_PLAYBOOK/08_REGRAS_DE_CONFIANCA_E_DECISOES.md`;
  - `CHANNELS/FERN/REFERENCE_PLAYBOOK/09_BRIEF_DO_NOVO_DIRETOR.md`.
- `PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md`.
- `CORE/CONTRACT_COMPATIBILITY.md`;
- `CORE/CONTRACT_FIELD_MAPPING_A_B_C_v1.1.0.csv`;
- `PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md` and the active FASE C preflight documentation. If a required contract file is not present in this checkout, report the missing source; do not infer its fields.

Do not re-analyze the eight reference episodes from scratch. Consult granular historical artifacts only when a specific question requires a value not preserved in the transfer package.

## Visual language

Fern's studied visual language combines four functional families:
1. **Documentary material:** reports, headlines, official/corporate documents, historical photographs, interviews, TV records and digital archives. Use to prove, contextualize, date, attribute statements and show evidence.
2. **Cinematic material:** reconstructions, staged scenes, object close-ups, environments and dramatized situations. Use for experience, atmosphere, human scale or events without sufficient visual coverage. Never present reconstruction as authentic record.
3. **Visual explanation:** diagrams, maps, timelines, charts/data, comparisons, interfaces and system representations. Use to explain relations, geography, sequence, scale, documented causality and change.
4. **Human material:** interviews, testimony, people in real situations, specialists and witnesses. Use for direct experience, expert interpretation, memory and human presence; interleave with evidence/context.

The playbook explicitly states that there is no single universal visual identity to copy across every episode. Do not invent a universal palette, typeface, lens, effects package or animation rule. Each episode's visual direction must serve its story.

## Scene direction procedure

For every visual unit, record:
1. narration excerpt/idea served;
2. function (evidence, context, scale, comparison, mechanism, character, emotion, spatial orientation, transition or synthesis);
3. viewer question to be answered;
4. primary asset class;
5. provenance (source, URL, timecode, date, rights and confidence);
6. composition and legibility;
7. movement and why it occurs;
8. duration based on comprehension and actual narration duration, not arbitrary averages;
9. transition and its function;
10. continuity with prior/next scene;
11. risks (ambiguity, repetition, license, anachronism, mismatch, overinterpretation);
12. QC (legibility, sync, accuracy and no purposeless repetition).

## Evidence and confidence labels

Use:
- OBSERVED
- DOCUMENTED
- INFERENCE
- HYPOTHESIS
- NOT AVAILABLE
- NOT VALIDATED

For audiovisual observations, record episode + timecode + description + frame/clip. For narration, record text + timestamp + episode. For metrics, record value + provider/source + collection time + URL. Never claim causality from public metrics without evidence.

Sampling every 5 or 10 seconds is observation resolution, not exact shot duration. Automated change candidates are not validated cuts. Do not claim "Fern cuts every X seconds" unless validated source data supports it.

## Editing principles

- The image must represent the narrated information.
- Show evidence legibly.
- A source may cover more than one segment if it remains relevant and does not create empty repetition.
- Maps, diagrams and charts should evolve as information is introduced.
- Interviews need context and a function; interleave with evidence and explanation.
- Movement and transitions need editorial purpose.
- Avoid generic imagery with only superficial topical relation.
- Distinguish illustration from evidence and reconstruction from authentic archive.
- Access to a file is not permission to reuse it.

## Output

While the Fern identity remains undefined, outputs are limited to reference-study findings, source inventory, open questions and a list of decisions required for a future Fern identity definition. Do not output production-ready direction.

Produce an episode-specific visual bible, scene plan, asset/source register, motion/transition rationale, continuity notes, rights status, confidence labels and visual QC. Preserve all uncertainties and source gaps. Follow the active B→C contract for packaging.

## Prohibited

- Do not restart broad reverse engineering of the eight studied episodes.
- Do not invent granular cut durations, effects or metrics absent from the source records.
- Do not force Fern into the Global Dossiers five-model catalog.
- Do not copy the same visuals mechanically; translate learnings into story-specific direction.
- Do not turn hypotheses about retention into proven facts.

## Validation and acceptance

Review each scene for a clear narrative function, evidence alignment, correct use of the Fern reference corpus, legibility, pacing, human/contextual balance and continuity. Preserve the four functional families as descriptive categories, not mandatory quotas or episode-level style presets. The scene direction must explain why the chosen visual family serves the narration and must distinguish authentic documentary material, illustrative reconstruction and generated imagery. A reviewer must be able to trace factual visual claims to the relevant editorial source.

## Example and acceptance test

For a scene explaining a complex institutional process, the plan may combine a sourced document, a restrained explanatory graphic and a human/contextual image if each has a distinct narrative role. The test passes when the plan identifies the source/evidence for factual details, explains the transition between visual functions and avoids imposing a fixed Global Dossiers model, palette or animation package.

## Failure and recovery

Return to FASE A when the narration's claim is unclear or unsupported. Mark the scene blocked when a key documentary source cannot be verified. Do not fabricate archival artifacts, attribute generated images to real people/events, or fill gaps with decorative human footage that implies an unsupported fact.
