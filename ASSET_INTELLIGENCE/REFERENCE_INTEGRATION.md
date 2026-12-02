# Asset Intelligence — reconciliation with the project archive

**Purpose:** preserve the useful work already present in the DOCUMENTARY_CHANNELS archive while maintaining one shared discovery/intake runtime. This document records boundaries; it does not replace channel-specific visual governance or phase contracts.

## 1. Existing source material and how it is used

| Existing archive component | What it already provides | Integration decision |
|---|---|---|
| `FASE_B_DIRECAO_VISUAL/VOX/CORE/ASSET_DISCOVERY_CORE.md` | Evidence hierarchy, context, authenticity, source and rights discipline | Retained as governing research principles for Vox; applied generically only where channel-neutral |
| `VOX/WORKFLOWS/DISCOVERY_WORKFLOW.md` | Claim-first research, source classes, original-source verification and gate | Operationalized by the Asset Research Skill |
| `VOX/WORKFLOWS/ASSET_SCORING.md` | Six-dimension 0–5 rubric and weighted score | Implemented by the shared `score` command with the same weights |
| `VOX/TOOLS/vox_asset_discovery.py` | Vox project CSV initialization/validation and an earlier score command | Not copied as a second shared downloader or registry. Its project scaffolding remains Vox-specific |
| `VOX/SCHEMAS/asset_discovery.schema.json` | Evidence role, provenance, license and selection vocabularies | Used as vocabulary guidance; channel handoff fields remain governed by the active B→C contract |
| `PHASE_B/ASSET_MANIFEST_SPEC_v1.0.0.md` and schema | Rich asset, claim, scene, provenance, rights and hash fields | Preserved as proposed extended manifest. It is not silently substituted for the active B→C v1.1.0 payload |
| `DOCUMENTARY_INTELLIGENCE/08_VISUAL_INTELLIGENCE_ENGINE/` | Requirements for narration interpretation, query planning, search, assessment, storyboard, gaps and audio synchronization | Treated as the intended end-to-end workflow specification, not as proof that the full Engine V1 was implemented |
| `FASE_C_EXECUCAO_TECNICA/PRODUCTION_SYSTEM/CORE/asset_registry.py` and its tests | Downstream registry of files already present in an imported FASE C delivery, including hashes and scene links | Remains a downstream FASE C intake/registry. It is not the public-source discovery engine and is not replaced by this module |

## 2. Scoring reconciliation

The archive contains a small naming discrepancy: the older Vox utility accepts a score called `provenance`, while the written `ASSET_SCORING.md` rubric defines `source_quality`. The shared runtime follows the written rubric exactly:

- relevance: 25%;
- authenticity: 20%;
- context match: 20%;
- source quality: 15%;
- visual value: 10%;
- license clarity: 10%.

Do not silently rename or equate `provenance` and `source_quality`. Provenance details remain separately recorded as evidence. Scores are triage only and never grant publication approval.

## 3. Runtime coverage

The shared runtime searches:
- Wikimedia Commons for image/video candidates;
- Library of Congress for photos, film/video, maps, books and manuscripts;
- Internet Archive for movies, images and text/document items.

Map and document search results from the Library of Congress are source-page candidates; preview thumbnails are not treated as direct downloadable source files. Internet Archive media URLs are resolved from item metadata rather than guessed.

The runtime handles bounded HTTPS acquisition from its allowlist, SHA-256 hashing, media metadata inspection, video frame sampling, PDF raster extraction and page rendering, JSONL inventory, candidate scoring and Core record registration. Candidate metadata and attribution details are preserved in Core metadata. Asset identifiers are episode-scoped; source identifiers remain provider/source scoped.

## 4. Phase and channel boundaries

- FASE A remains the authority for claims, facts, approved narration and evidence.
- FASE B remains the authority for visual function, claim/scene mapping, channel identity, selection and visual approval.
- FASE C remains the authority for technical preparation, imported delivery validation, timeline, animation, render and technical QC.
- CORE stores shared source/asset records and event history; it does not make editorial or legal decisions.
- The five Global Dossiers visual models remain independent and episode-locked. This asset runtime does not choose or alter the model.
- Fern's visual identity remains undefined/unapproved. Do not infer or prescribe it from the Fern research archive.

## 5. Remaining homologation boundary

The live technical acceptance (GitHub Actions run #3) has now demonstrated, for one still-image case, live provider responses from Wikimedia Commons, Library of Congress and Internet Archive, followed by candidate selection, download, metadata inspection, JSONL inventory and Core registration with a matching SHA-256. A manual visual check of the original source URL was also recorded during the later audit; it was not a hash-bound approval and did not validate a real episode claim.

Still requiring broader or production-level evidence:
1. repeated provider/media-type reliability and rate-limit behavior;
2. semantic interpretation of downloaded images/video frames in the episode workflow, recorded against the exact asset hash;
3. human review of rights, attribution and permitted use against the exact SHA-256;
4. claim/scene relationship and storyboard validation in a real approved episode.

Accordingly, report Stage 4's shared technical acquisition/intake path as **RUNTIME-VERIFIED for one still-image case**. Do not report the full Visual Intelligence Engine V1 or production use as homologated, and do not mark any downloaded candidate as legally cleared.
