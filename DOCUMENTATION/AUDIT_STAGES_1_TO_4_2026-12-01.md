# Audit of work Stages 1–4 — 2026-12-01

**Repository:** `andrenig-lab/Documentary_Channels`  
**Branch:** `architecture/portable-agent-skills`  
**PR:** #5 — keep open, Draft and unmerged  
**Authority:** first conversation and approved project instructions; `DECISIONS/PROJECT_DECISION_LEDGER.md`  
**Purpose:** reconcile work introduced during continuation chats, identify scope drift and remove clearly unnecessary artifacts.

## 1. Important naming clarification

The approved project architecture has **three phases**, not five numbered phases:

- FASE A — Produção Editorial;
- FASE B — Inteligência e Direção Visual;
- FASE C — Execução Técnica.

The repository and continuation history explicitly name **Stage 4 — Asset Intelligence**. Stages 1–3 are used here as audit groupings for the preceding foundation, knowledge/visual specification and A/B/C integration work. They are not being promoted into a new canonical project architecture. A future “Stage 5” must be defined as an execution milestone under A/B/C, not as a fourth production phase.

## 2. Stage 1 — Integrated architecture and Skills

**Finding: ALIGNED; retain.**

Verified:
- One user-facing documentary factory, from idea to reviewed MP4.
- One central `documentary-orchestrator`; specialist Skills are internal modules.
- 22 canonical Skill packages: one orchestrator and 21 specialists.
- The routing map defines phase ownership, specialist selection and stop conditions.
- The Decision Ledger and root operating contract enforce the first-conversation authority rule.

Evidence:
- `PROJECT/PROJECT_CHARTER.md`
- `AGENTS.md`
- `DECISIONS/PROJECT_DECISION_LEDGER.md`
- `AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.1.md`
- `AGENT_SKILLS/SKILL_COVERAGE_MATRIX_v1.0.3.md`
- Agent Skills Validation #608 passed on the current code checkpoint.

Boundary:
- Static package validation is not proof that Codex, Claude Code or Antigravity discovers and invokes the Skills. That remains a later runtime test.
- The 22 Skills are not 22 separate user-facing products or workflows. Do not collapse them into one giant file, and do not expose routine specialist routing as a user task.

No Stage 1 file deletion is justified by this audit.

## 3. Stage 2 — Editorial knowledge, channel separation and visual direction

**Finding: ALIGNED; retain with explicit provisional boundaries.**

Verified:
- Phase A v1.1.0 source package: 10/10 top-level documents restored and SHA-256 checked against the original archive; 13/13 templates and the A/B/C contract are present.
- DOCUMENTARY_INTELLIGENCE: the original protected source archive contains 218 files. Its inventory and content audit are recorded separately; the protected source corpus was not rewritten or mirrored wholesale into GitHub.
- Global Dossiers has exactly five independent visual models. FLAT VECTOR 2D is an internal module of MIXED MEDIA MOTION GRAPHICS.
- Fern material remains a reference playbook only. Fern's visual identity is not approved and must not inherit the Global Dossiers catalog.
- The source-grounded comparative audit did not justify rewriting the five Global Dossiers manuals.

Evidence:
- `PHASE_A/SOURCE_PACKAGE_MANIFEST_v1.1.0.md`
- `DOCUMENTARY_INTELLIGENCE/SOURCE_ARCHIVE_MANIFEST_v1.0.0.md`
- `DOCUMENTARY_INTELLIGENCE/CONTENT_AUDIT_v1.0.0.md`
- `VISUAL_MODELS/GLOBAL_DOSSIERS/REFERENCE_COMPARATIVE_AUDIT_v1.0.0.md`
- `CHANNELS/FERN/CHANNEL_STATUS.md`

Boundary:
- The Fern playbook is not an approved Fern style manual.
- The five-model comparison used sampled reference frames; it is not a full frame-by-frame audit or a finished episode render.
- The protected DOCUMENTARY_INTELLIGENCE source remains unchanged.

No Stage 2 file deletion is justified by this audit.

## 4. Stage 3 — Phase contracts and A→B→C integration

**Finding: IMPLEMENTED AND SYNTHETICALLY TESTED; production/runtime homologation remains open.**

Verified:
- Phase ownership remains A editorial / B visual / C technical.
- The A→B adapter, Visual Planning v2 mapping, Vox B→C exporter, delivery extraction/validation, rights gate, Skill handoff validator and Core state are integrated in repository tests.
- The active Vox B→C v1.1.0 contract remains the operational delivery contract.
- Structured scene visual specifications and the Visual Handoff Index are additive/optional. They preserve richer Phase B intent but do not silently replace B→C v1.1.0.
- The external Preflight/Execution Core source findings and Visual Intent/structured-spec bridges are documented separately. Patches are not claimed installed on the user's Windows system.

Evidence:
- Core Tests #790: 153/153 Windows and 153/153 Ubuntu.
- Agent Skills Validation #580: all jobs passed.
- `CORE/VOX_BC_EXPORTER_v1.1.0.md`
- `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md`
- `CORE/SCENE_VISUAL_SPECS_RUNTIME_ADAPTER_v1.0.0.md`
- `PHASE_B/CONTRACTS/VOX_DELIVERY_CONTRACT_v1.1.0.md`

Still not proven:
- actual agent-runtime Skill invocation;
- complete reproducible exact-source Preflight v0.2.2 + Execution Core v0.1.0 run for the latest structured sidecar;
- installation on the user's Windows machine;
- real engine execution, animation, render, mux or audiovisual QC.

Scope control:
- Keep the structured visual sidecar as an **optional proposed extension**, not a mandatory replacement contract.
- Do not promote scene-composition schemas or patchers to production status merely because their validators pass.
- Do not delete the existing Pillow/FFmpeg production baseline or rewrite the external FASE C source.

No destructive Stage 3 cleanup is justified until a complete dependency/reference check proves a candidate artifact is unused. Historical schema versions and superseded reports are retained for now as traceable history, not as active contracts.

## 5. Stage 4 — Asset Intelligence

**Finding: IMPLEMENTED; one live still-image acquisition path runtime-verified; full semantic/production acceptance remains open.**

Implemented:
- Search across Wikimedia Commons, Library of Congress and Internet Archive.
- Candidate metadata and source/provenance preservation.
- Weighted candidate triage; score does not grant publication eligibility.
- Bounded HTTPS download, allowlist and redirect checks.
- SHA-256 hashing, image/video/PDF metadata handling, video frame sampling, PDF extraction/rendering.
- JSONL inventory and adapter into the existing Core source/asset records.
- Pending/unknown rights remain blocked; approval is not automated.

Evidence:
- Core Tests #832: Ubuntu and Windows passed, including Core and Asset Intelligence tests and package checks.
- Agent Skills Validation #608: all three jobs passed.
- One-time live workflow #3 passed: each of the three providers returned five candidates for the Apollo 11 query; one Wikimedia still was downloaded, metadata-inspected, inventoried and registered in a temporary Core workspace. The stored Core SHA-256 matched the downloaded file.

Important correction:
- The live runner inspected image metadata (format, dimensions and color mode). It did **not** perform multimodal semantic interpretation. The earlier wording that described semantic visual inspection as passed was incorrect and has been corrected in `ASSET_INTELLIGENCE/STAGE_4_COMPLETION_REPORT.md`.
- No human rights/attribution approval was performed. The selected candidate remains `PENDING_REVIEW`.
- No claim-to-scene validation against a real approved episode was performed.

Therefore:
- **Technical acquisition/intake path:** runtime-verified for one still-image case.
- **Basic semantic visual review:** manually performed during this audit on the original Wikimedia source image URL; it depicts a lunar module on the lunar surface and an astronaut in the foreground. The description is not a hash-bound approval and does not establish mission/date or claim relevance.
- **Human rights/attribution approval:** pending per asset.
- **Real episode claim/scene validation:** pending.
- **Production homologation of Stage 4:** not complete.

## 6. Cleanup performed in this audit

Removed from the branch after the one-time live run:
- `ASSET_INTELLIGENCE/live_homologation.py`
- `.github/workflows/asset-intelligence-live.yml`

Reason: these were temporary acceptance harnesses, not required production runtime components or permanent CI jobs. The successful GitHub Actions run #3 remains as evidence. The normal unit-test workflow still covers Asset Intelligence changes.

Corrected:
- `ASSET_INTELLIGENCE/STAGE_4_COMPLETION_REPORT.md` now distinguishes metadata inspection from semantic visual review and no longer claims the latter passed.

## 7. Items deliberately retained, not promoted

These items are not treated as active production contracts:
- proposed scene-composition schemas and mappings;
- structured visual-spec sidecar and runtime bridge;
- source-level Visual Intent patches;
- Fern reference playbook;
- historical/superseded compatibility reports.

They remain because the current adapter tests, compatibility documentation or provenance history refer to them. Removing them without a repository-wide dependency check risks breaking verified integration or erasing the reason for a later correction. Their status remains explicitly proposed, optional, provisional or superseded.

## 8. Overall decision and next gate

The audit finds no justification to rewrite the Core, rebuild the Skills, alter the five Global Dossiers models, define Fern's identity, replace B→C v1.1.0, or start a new parallel asset system.

**Stages 1–3 are aligned at repository/specification and synthetic-integration level. Stage 4's technical acquisition path has one successful live run and the sample source image received a basic manual visual check. Hash-bound approval, human rights/attribution review and real-episode claim/scene validation remain open.**

Do not declare the entire Stage 4 production-homologated. Do not start a production-render milestone on the strength of these results. The next milestone should be scoped against the original project goal and the remaining gates above; it is not a new FASE D.
