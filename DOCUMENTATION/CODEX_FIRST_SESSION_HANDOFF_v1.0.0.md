# First Codex Session — DOCUMENTARY_CHANNELS Handoff

**Version:** 1.0.0  
**Purpose:** start Codex without losing project decisions or wasting usage on broad repeated analysis.

## Skill discovery bootstrap\n\nFrom the repository root, run:\n\n```powershell\npython scripts/sync_agent_skills.py --target codex --dry-run\npython scripts/sync_agent_skills.py --target codex\n```\n\nReview dry-run output first. If a local destination conflict appears, stop and inspect it; do not use `--force` automatically.\n\n## Read-only first task

Do not edit, delete, rename, move or generate files in this first session.

Read:
- `AGENTS.md`
- `README.md`
- `AGENT_SKILLS/README.md`
- `ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md`
- `PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md`
- `PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md`
- `VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md`
- `VISUAL_MODELS/GLOBAL_DOSSIERS/README.md`
- `PHASE_B/VISUAL_PLANNING_V2/`
- `CHANNELS/FERN/REFERENCE_PLAYBOOK/README.md`
- `PHASE_C/ACTIVE_PRODUCTION_SYSTEM_CAPABILITY_BASELINE_v1.0.2.md`
- `VISUAL_MODELS/VISUAL_MODEL_TECHNICAL_CAPABILITY_MATRIX_v1.0.0.md`
- `TOOL_CONTRACTS/README.md`
- existing CORE and PHASE_C implementation/status docs.

## Required audit

Return a concise but evidence-based report with:
1. actual repository structure and current branch/commit;
2. existing Core and Phase C components that must be preserved;
3. skill packages present/missing;
4. contract/schema consistency issues;
5. current engine/provider capability evidence, separated into PLANNED, DECLARED, INSTALLED, SMOKE_TESTED, INTEGRATION_TESTED and PRODUCTION_VERIFIED;
6. risks and missing tests;
7. exact steps needed to install/discover canonical Skills in Codex;
8. one recommended first vertical slice.

Do not re-run broad research or re-explain the architecture already documented. Read source files only when a specific gap needs inspection.

## First vertical slice

Recommend a small, testable scene path rather than a full episode:
- read one approved scene plan;
- use one image-generation provider only if configured and authorized;
- import one background and two foreground elements;
- validate format, dimensions, alpha/mask and hashes;
- create deterministic layered composition in Remotion;
- render preview and contact sheet;
- probe duration/FPS/resolution with FFprobe;
- verify narration/audio was not modified;
- return preview, report, logs and exact environment details.

The user approves before any external account connection, credit-consuming generation or broad implementation.

## Critical limits

- Do not assume Google Flow has an official public API. A browser MCP is an optional, unofficial UI adapter and must be reviewed before use.
- Do not assume free quotas are permanent or available to every account. Check current provider UI/docs at execution time.
- Do not assume the local GTX 970 can execute modern generative video models.
- Do not treat 2D zoom as true 3D diorama.
- Do not treat model catalog recognition or a synthetic smoke test as aesthetic/production homologation.
- Do not alter approved narration to fit visuals.
