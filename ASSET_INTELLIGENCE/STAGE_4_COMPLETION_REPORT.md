# Stage 4 — Asset Intelligence completion and acceptance report

**Branch:** `architecture/portable-agent-skills`  
**Scope:** shared documentary asset discovery, evaluation, intake and Core registration.  
**Status:** **IMPLEMENTATION BASELINE COMPLETE · PRODUCTION HOMOLOGATION PENDING**

## 1. Source archive reconciliation

The supplied `DOCUMENTARY_CHANNELS.zip` was inspected. It contains 760 files (~292.5 MB) and includes useful prior work that was not represented in the previous Stage 4 audit:

- Vox evidence hierarchy and discovery workflow;
- Vox six-dimension asset scoring;
- Vox-specific CSV initialization/validation utility and asset vocabulary;
- proposed Phase B extended asset manifest;
- Visual Intelligence Engine V1 requirements and data model;
- downstream FASE C Asset Registry and its hash/scene-link behavior.

The integration boundaries are recorded in `REFERENCE_INTEGRATION.md`. Existing components were reused conceptually and kept in their owning phases; no duplicate Vox downloader or replacement FASE C registry was created.

## 2. Implemented in the repository

- Extended provider search to distinguish images, video, maps and documents:
  - Wikimedia Commons: image/video;
  - Library of Congress: photos, film/video, maps, books and manuscripts;
  - Internet Archive: movies, images and text/document items.
- Prevented LOC film, map and document preview images from being treated as direct source downloads.
- Added the documented six-dimension weighted candidate-scoring command (25/20/20/15/10/10).
- Scoring is explicitly triage-only. It never sets publication eligibility; unresolved rights, weak authenticity or weak context remain blockers.
- Improved Core registration:
  - preserves provider metadata, creator, attribution, license, query and source URL;
  - records access time;
  - uses episode-scoped asset IDs and reusable provider/source IDs;
  - preserves `PENDING` / `UNKNOWN` rights and `PENDING_REVIEW` approval.
- Updated the asset research Skill and documentation to follow the archive's claim-first workflow and preserve the difference between direct evidence, contextual material, explanation and reconstruction.
- Corrected the Core Tests pull-request path filter so changes under `ASSET_INTELLIGENCE/**` run the tests.

## 3. Validation evidence

- Core Tests workflow run **#823**: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46641646827
- Ubuntu job completed successfully, including Core unit tests, Asset Intelligence tests, wheel build and package verification.
- Windows job's Core tests and Asset Intelligence test step completed successfully; final job status must be checked before calling the full workflow green.
- Tests are synthetic/network-mocked. They validate parsing, classification, rights-state handling, scoring, source/asset persistence, episode-scoped IDs, download allowlist and Internet Archive resolution. They do not prove live provider reliability or production use.

## 4. Explicitly not claimed

This Stage 4 implementation does not claim:
- full Visual Intelligence Engine V1 implementation (the supplied archive itself labels that document as a specification, not a validated runtime);
- semantic embedding/vector search;
- a dedicated vision-model API adapter;
- automated legal interpretation or rights clearance;
- a real episode's claim-to-scene/storyboard acceptance;
- production approval of any downloaded asset.

The downstream FASE C Asset Registry remains a separate delivery-time component. Its `render_eligible` flag is not a substitute for the project-owned rights gate.

## 5. Remaining production-homologation gates

1. Execute one live run in the intended runtime: provider search → selected candidate → allowed download → inspection → inventory → Core registration.
2. Have the multimodal agent inspect actual downloaded image/video content and record the visual interpretation, uncertainty and relevant time ranges.
3. Complete human review of provenance, rights, attribution and permitted use, bound to the exact SHA-256.
4. Verify claim/scene relationships in a real approved episode and its active B→C contract.

Until these gates have real evidence, the correct status remains **IMPLEMENTED / TESTED-SYNTHETIC**, not **RUNTIME-VERIFIED** or **PRODUCTION-HOMOLOGATED**.

## 6. Scope protection

- Do not duplicate the existing Vox CSV tool or the FASE C delivery Asset Registry.
- Do not alter the five Global Dossiers visual models or infer a Fern visual identity.
- Do not modify the active A/B/C contract or silently promote the proposed extended manifest to the production contract.
- Keep the repository as the canonical source of truth.
