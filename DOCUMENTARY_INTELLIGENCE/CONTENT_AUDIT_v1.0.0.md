# DOCUMENTARY_INTELLIGENCE — Content Audit v1.0.0

**Audit date:** 2026-12-01  
**Scope:** source content and methodological claims in the original DOCUMENTARY_INTELLIGENCE archive.  
**Authority:** this report describes the source corpus; it does not create or approve new DOCUMENTARY_CHANNELS rules.

## 1. Source integrity and scope

The original archive `DOCUMENTARY_CHANNELS(1).zip` was recovered from the user's Library and reverified:

- Archive size: 123,402,188 bytes.
- Archive SHA-256: `daf56b3338a3137174d9a1418a313e0ef9c9265d73a4930821e14bebb011a4d2`.
- Archive entries: 1,068.
- Exact `DOCUMENTARY_CHANNELS/DOCUMENTARY_INTELLIGENCE/` subtree: 218 files / 4,794,783 uncompressed bytes.
- Composition: 140 TXT, 70 CSV, 8 GZ.
- The full subtree was extracted into an isolated verification directory. The protected original source archive and source base were not modified.
- Per-file path, size and SHA-256 inventory: Library path `/DOCUMENTARY_CHANNELS/DOCUMENTARY_INTELLIGENCE_SOURCE_FILE_INVENTORY_v1.0.0.csv`; 218 rows; SHA-256 `c8825577aa180b203bd8a240c3beb19bc4b04a2cf4abd25e21c06a53242add2b`.

The previous 210-file extraction omitted the eight FERN `.info.json.gz` metadata sidecars. All eight are present in the complete verification extraction and inventory. The source files themselves remain outside GitHub under the protected-source rule.

## 2. What the source corpus actually contains

| Source area | Files | Source role |
|---|---:|---|
| `00_GUIA_DO_PROJETO` | 16 | Project instructions, research protocol, source/evidence standards, visual search methodology, audiovisual map standard and operational templates |
| `01_REFERENCIA_FERN` | 23 | Channel registration, sample criteria, eight-episode registry, eight transcripts, one initial visual decoupage, metadata and compressed video metadata sidecars |
| `02_YOUTUBE_E_METRICAS` | 16 | Public metrics, packaging/title analysis, public/private metric distinctions, recommendation-system notes and limitations |
| `03_MARKETING_E_SEO` | 31 | Integral SEO map, demand research, 40-query matrix, eight episode-level quantitative outputs, SEO/narrative matrices and source/limitation records |
| `04_PSICOLOGIA_E_RETENCAO` | 3 | Qualitative attention/retention principles and their application to the eight-episode sample |
| `05_ENGENHARIA_REVERSA_AUDIOVISUAL` | 117 | Individual narrative/visual analyses, scene maps, sampled frame registers, comparative studies, opening analyses and technical reports |
| `07_DOCUMENTARY_PLAYBOOK` | 3 | Consolidated editorial/production playbook, retention/production addendum and closure report |
| `08_VISUAL_INTELLIGENCE_ENGINE` | 6 | Visual planning rules, functional flow, requirements, data schema, technical specification and closure report |
| `09_PRODUCAO_E_AUTOMACAO` | 1 | Proposed Python/visual-generation/animation/Remotion/quality-control architecture |
| `10_VALIDACAO_E_RESULTADOS` | 2 | Documentary closure and pilot-validation criteria |

The archive index mentions `06_INTELIGENCIA_DE_FONTES_VISUAIS`, but no `06_*` directory exists in the actual subtree. Visual-source methodology, evidence standards and templates are present under `00_GUIA_DO_PROJETO`; related audiovisual research is present under `05_ENGENHARIA_REVERSA_AUDIOVISUAL`. Do not invent a missing directory or imply that it exists in the archive.

The eight Fern transcripts and metadata are present, but the subtree is not a complete set of original video files. The 218 entries are TXT, CSV and compressed metadata sidecars; there are no raw video, audio or image files in this subtree. The corpus includes sampled visual/frame data and technical records, not a fully validated shot-by-shot decoupage for every episode.

The FERN_001 catalog record resolves an apparent title variation: `The Dumb Design of iPhones` is the identified official title; `The iPhone Battery Conspiracy` is explicitly recorded as an alternate title found in catalogs. Treat these as one episode/ID, not two separate sample entries.

## 3. Findings by research phase

### FASE 06 — YouTube and metrics

The source documents distinguish public counts and signals from private YouTube Studio metrics. They record public observations and packaging analysis for eight Fern episodes, while explicitly documenting that:
- complete visual inspection of all eight thumbnails was not completed;
- reliable historical 24-hour, 7-day and 28-day view windows were unavailable;
- external counters diverged;
- private CTR and retention were not available;
- the sample cannot prove causality or a universal performance formula.

Use these outputs as exploratory reference and hypothesis inputs, not as measured retention or CTR evidence.

### FASE 07 — Integral SEO

SEO was explicitly evaluated across topic choice/framing, search intent, entities, narration vocabulary, opening, development, title, thumbnail, description and discovery. The package includes a 40-query matrix and eight episode-level quantitative outputs.

Limitations recorded by the source:
- Google Trends values are relative indices, not absolute search volume;
- region and measurement units differ between exports;
- search type was not confirmed in every file;
- private YouTube Studio data is unavailable;
- no causal SEO-performance relationship was demonstrated.

This supports treating SEO as an end-to-end editorial concern, not a title/thumbnail-only task. It does not support keyword stuffing or a guaranteed ranking formula.

### FASE 08 — Attention and retention

The report defines six qualitative principles: purposeful curiosity, narrative progression, characters/consequences, controlled cognitive load, narration-image synchronization and narrative reward.

The source explicitly states that these are qualitative interpretations of the sample and learning/multimedia principles, not measurements of Fern's retention or proof that a specific technique caused performance.

### FASE 09 — Comparative narrative/audiovisual analysis

The report identifies four source-level narrative mechanisms:
- investigation;
- revelation;
- transformation;
- explanation of a mechanism.

It also proposes an adaptable progression from opening/question through context, agents/conflict, evidence, consequence and conclusion. It warns that the eight-episode sample is exploratory and that sampled openings do not equal complete shot-by-shot analysis.

**Important taxonomy distinction:** the source-level four mechanisms above are not the same taxonomy as the current approved FASE A operational motors (character, question, biographical/transformation, system/institution). Preserve both with their provenance and purpose; do not silently replace the approved FASE A taxonomy with the FASE 09 source classification or merge them into one list.

### FASE 10 — Documentary Playbook

The Playbook consolidates a workflow from topic selection and research through structure, integral SEO, script, narration, visual planning, visual production, editing and QC. It repeats the rule that approved narration is the temporal reference and must not be cut or accelerated merely to fit images.

The source explicitly calls the production target (two documentaries per week / approximately one day per documentary) aspirational and unproven. Efficiency must be measured in real productions.

### FASE 11 — Visual Intelligence Engine

The Engine is a functional/technical specification, not implemented software. It describes:
- ingesting script, audio, dossier and project configuration;
- semantic interpretation and segmenting;
- identifying claims, entities and events;
- determining visual needs;
- generating targeted research;
- recording sources, assets, timestamps and rights;
- evaluating assets;
- producing a narration-synchronized storyboard;
- identifying visual gaps and exporting planning data.

Human review remains required for factual accuracy, source identity, visual correspondence, rights, editorial approval and final QC. The report explicitly states there is no proof of full implementation, production performance or end-to-end automated execution.

Some module labels are conceptual identifiers; the source warns that they do not imply technical equivalence with market/trading indicators.

### FASE 12 — Production and automation

The source proposes Python for orchestration, Google Flow for visual generation, ComfyUI for local visual workflows, Remotion for composition/motion graphics/rendering, and audio tools for narration preparation and synchronization.

These are source-era tool proposals, not proof of implementation, compatibility, approval or suitability for the current DOCUMENTARY_CHANNELS environment. The report explicitly leaves tool availability and quality to implementation tests and states that no complete automation or end-to-end execution is proven.

### FASE 13 — Validation and closure

The source closes the documentary research/documentation cycle, not operational validation. It explicitly requires a real pilot to test source traceability, editorial promise, SEO, narrative progression, audio/visual synchronization, maps/documents/graphics/animation, legibility, visual repetition, final-file integrity and production time.

## 4. Source-level constraints worth preserving

The corpus consistently emphasizes:
- narration as the temporal spine of the audiovisual plan;
- traceable sources and separate factual confidence from usage rights;
- no invented timestamps;
- no presenting generic illustration or reconstruction as authentic evidence;
- visual assets linked to specific narration segments and claims;
- human review for facts, rights, context, synchronization and editorial approval;
- visual variety driven by narrative function rather than decorative movement;
- a final pilot before claiming operational efficiency or quality.

These are source findings and methods. Their adoption in DOCUMENTARY_CHANNELS is governed by the current approved A/B/C contract and the first-conversation decision record.

## 5. Precedence against current DOCUMENTARY_CHANNELS decisions

The source archive is a Fern-centered didactic study, not the authority for current channel identity or technical choices. The following already-approved project decisions remain controlling where source proposals differ:

- Fern is an editorial/narrative reference, not a visual template for Global Dossiers. Fern visual identity remains undefined.
- Global Dossiers uses the five approved visual models; one model is selected and locked per episode. `FLAT VECTOR 2D` is a module inside `MIXED MEDIA MOTION GRAPHICS`, not a sixth model.
- Text-to-Video is prohibited in the approved visual workflow. Text-to-Image is followed by user review/approval; Image-to-Video is optional and selective. Procedural 2D/2.5D/3D animation and code-driven motion remain valid options.
- Approved narration/audio is immutable: do not cut, accelerate, stretch, shorten, reorder or replace it to fit visuals.
- Google Flow is a replaceable provider, not an architectural dependency.
- FASE A owns editorial production; FASE B owns visual intelligence/direction and visual handoff; FASE C owns technical assembly, animation, render and technical/audiovisual QC.
- Codex and any other agent runtime are later operator choices, not architecture dependencies.

This list records existing approved decisions; this audit does not amend them.

## 6. What this audit does not establish

- It does not prove the Fern method causes higher views or retention.
- It does not provide private analytics or verified historical CTR/retention.
- It does not complete the missing full visual decoupage of all eight episodes.
- It does not verify every asset's provenance, license or commercial-use rights.
- It does not establish that the Visual Intelligence Engine or automation was implemented.
- It does not validate Google Flow, ComfyUI, Remotion or any local rendering stack for the current hardware.
- It does not establish production time, cost, audience performance or pilot success.

## 7. Next work

1. Compare each of the five Global Dossiers visual manuals against the original Vox prompts/reference material. Preserve model-specific grammar; do not use Fern as the visual source.
2. Map transferable source mechanisms to the owning DOCUMENTARY_CHANNELS Skills/contracts, recording whether each is observed, inferred, proposed or approved.
3. Keep source content protected. Use the archive and its hash inventory for evidence; do not mirror or rewrite the 218 source files without explicit authorization.
4. Only after architecture and Skills are coherent, prepare the Codex transition; do not start Codex or a real production pilot without the user's instruction.
