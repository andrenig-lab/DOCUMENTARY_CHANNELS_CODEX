# Stage 4 — Asset Intelligence completion and acceptance report

**Branch:** `architecture/portable-agent-skills`  
**Scope:** shared asset discovery, evaluation, intake and Core registration.  
**Status:** **IMPLEMENTED · LIVE TECHNICAL HOMOLOGATION PASSED FOR ONE STILL-IMAGE PATH · SEMANTIC REVIEW AND PER-ASSET APPROVAL PENDING**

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

### Automated unit and package validation

- Core Tests workflow run **#832**: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46648666628
- Ubuntu and Windows jobs completed successfully, including Core unit tests, Asset Intelligence unit tests, wheel build and package verification.
- Agent Skills Validation run **#608**: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46648666451
- All three jobs passed.

### One-time live provider-to-Core technical acceptance

- Temporary live acceptance workflow run **#3**: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46648666468
- Result: `LIVE_TECHNICAL_HOMOLOGATION_PASSED`.
- Query used: `Apollo 11 1969`.
- Wikimedia Commons returned 5 candidates; Library of Congress photos returned 5; Internet Archive movies returned 5.
- Selected candidate: Wikimedia Commons, “Apollo 11 Lunar Lander - 5927 NASA.jpg”.
- The original image downloaded successfully: 865,510 bytes, JPEG, 2336 × 2352, RGB.
- SHA-256: `e47110e36e76b7d002a855067ac24820e0aeb0608cc1c1777c26edef7986af3a`.
- Image metadata inspection, JSONL inventory write and Source/Asset registration in a temporary Core workspace all passed. The Core record SHA-256 matched the downloaded file exactly.
- **The automated workflow did not perform semantic visual inspection.** Pillow verified file format, dimensions and color mode only. During the subsequent cross-stage audit, the original Wikimedia image URL was also visually inspected manually: it visibly depicts a lunar module on the lunar surface and an astronaut in a spacesuit in the foreground. The image alone does not establish the exact mission/date or prove its relevance to a particular narration claim. This manual visual check was not a hash-bound approval.
- The run deliberately preserved `rights_status=PENDING` / `approval_status=PENDING_REVIEW`; the provider's “Public domain” label is metadata for human review, not legal clearance.

The live test validates the technical chain for one still image only. It does not validate every media type, all catalog edge cases, a full episode's claim-to-scene plan, or a dedicated vision-model API adapter.

The temporary runner and workflow were removed after the one-time acceptance. The successful run remains as evidence; no permanent live-provider CI job or extra runtime entry point was retained.

## 4. Explicitly not claimed

This Stage 4 implementation does not claim:
- full Visual Intelligence Engine V1 implementation (the supplied archive itself labels that document as a specification, not a validated runtime);
- semantic embedding/vector search;
- a dedicated vision-model API adapter;
- automated legal interpretation or rights clearance;
- hash-bound semantic visual approval of the downloaded Apollo image;
- a real episode's claim-to-scene/storyboard acceptance;
- production approval of any downloaded asset.

The downstream FASE C Asset Registry remains a separate delivery-time component. Its `render_eligible` flag is not a substitute for the project-owned rights gate.

## 5. Remaining operational gates

1. Live provider search → candidate selection → allowlisted download → metadata inspection → inventory → Core registration: **PASSED for one still-image candidate**.
2. Basic semantic visual review of the source image: **MANUALLY PERFORMED DURING AUDIT**; hash-bound asset approval and scene/claim relevance assessment: **PENDING**.
3. Human review of provenance, rights, attribution and permitted use, bound to the exact SHA-256: **PENDING per asset**.
4. Verification of claim/scene relationships in a real approved episode and its active B→C contract: **PENDING until a real approved episode package is supplied**.

Accordingly, Stage 4's shared technical acquisition and registration path is **RUNTIME-VERIFIED for one still-image case**, and a basic manual visual description was recorded for the source image. Stage 4's reusable technical capability is complete at this level; per-asset hash-bound review, rights clearance and real-episode validation remain production gates. Stage 4 is not production-homologated. A particular asset is not publication-ready until its semantic/editorial and rights review is approved, and production use is not homologated against a real episode until gate 4 is exercised.

## 6. Scope protection

- Do not duplicate the existing Vox CSV tool or the FASE C delivery Asset Registry.
- Do not alter the five Global Dossiers visual models or infer a Fern visual identity.
- Do not modify the active A/B/C contract or silently promote the proposed extended manifest to the production contract.
- Keep the repository as the canonical source of truth.
