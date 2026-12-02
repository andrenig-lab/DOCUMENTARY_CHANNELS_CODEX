# Architecture recovery and environment preparation — 2026-12-02

## Recovery source and method

Compared `main` at `ff0736d` to candidate snapshot `d90c89d876afb633ace7652196b5b275e5ff8e26` (`architecture/portable-agent-skills`). The worktree was clean before synchronization and `git pull --ff-only origin main` reported already up to date.

Recovered the candidate's missing project architecture, phase contracts, platform adapters, skill system, validators, reports, visual model governance, Global Dossiers references, provisional Fern playbook, Asset Intelligence, and FASE C adapters/probes. Existing Core files were merged from the reviewed snapshot so its contracts and tests stay consistent with the added modules. The existing bootstrap audit prompt was kept because the candidate deletes it and no replacement was required to recover the architecture.

## Architecture retained

- FASE A owns editorial research, script, approved narration/audio and editorial sign-off.
- FASE B owns visual model selection, asset research, scene/continuity planning, and visual approval.
- FASE C owns technical intake, timing, composition, animation, rendering and QC.
- Approved narration/audio are gated by identity/hash and duration; visual timing must fit measured audio. The Core remains the Python orchestrator and validator.
- FFmpeg/FFprobe remain responsible for media inspection and finalization. Remotion is a complementary deterministic 2D/2.5D renderer. Blender remains optional and was not installed.
- Global Dossiers keeps five separate models; Flat Vector 2D is a Mixed Media module. The episode model is locked. Fern's visual identity remains undefined.
- Google Flow is not automated or connected. Current official material describes Flow as a creative application; official Veo/Gemini and Vertex AI APIs are separate developer interfaces. No unofficial API, browser automation, cookies, or credentials are used.

## Recovered and adapted areas

- Added root `AGENTS.md`, project entry `SKILL.md`, 22 specialized skills and routing/coverage/handoff standards, with sync and validation scripts.
- Added PHASE_A and PHASE_B source packages, templates, schemas and handoff documentation.
- Added FASE C runtime bridges, renderer adapter contract, structured visual handoff, capability gates, and synthetic integration probes. They do not claim a production render.
- Added `TOOL_CONTRACTS`, `PLATFORM_ADAPTERS`, `VISUAL_MODELS`, `ASSET_INTELLIGENCE`, project decision ledger, reconciliation reports, and Fern/Global Dossiers channel references.
- Preserved the prior `BOOTSTRAP/CODEX_INITIAL_AUDIT_PROMPT_v1.0.0.md`; the candidate's deletion was excluded.
- Added local-only ignore rules and a separate Remotion scaffold; no media, models, caches, or dependencies are committed.

## Test evidence

Recorded results and limits are in [Environment State](ENVIRONMENT_STATE_2026-12-02.md). In addition to the unit/contract suites, FFmpeg produced and FFprobe inspected a one-second H.264/AAC smoke sample. Remotion rendered the 90-frame synthetic demo. WhisperX CPU and the isolated GTX 970 CUDA stack both aligned six words from the same 2.40375-second synthetic audio. These checks do not constitute a real episode, production render, long-form GPU benchmark, or audiovisual quality approval.

## Tool and provider review

- Google Flow remains a user-facing creative application, and the official material reviewed does not document a public API to automate the Flow application itself. Google's separate Veo developer APIs are documented for Gemini/Vertex AI. No Flow account, credentials, unofficial endpoint, or browser automation was used; the provider review is recorded in `TOOL_CONTRACTS/GOOGLE_FLOW_MCP_PROVIDER_REVIEW.md`.
- Blender was not installed because no validated Blender-specific requirement was present for the current 2D/2.5D path.

## Finalization

The 22 canonical skills were synchronized into `.agents/skills` after a dry-run reported no conflicts. The only planned Git destination is `origin/main` in `DOCUMENTARY_CHANNELS_CODEX`; the separate original repository and PR #5 remain untouched.
