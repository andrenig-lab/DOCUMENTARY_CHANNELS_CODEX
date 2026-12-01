# First Codex Session — DOCUMENTARY_CHANNELS Handoff

**Version:** 1.0.0  
**Purpose:** prepare a future Codex session without losing project decisions or wasting usage on broad repeated analysis.

## Historical decision authority — read before anything else

The complete first conversation `Texto colado(2).txt` is the sole historical authority. `Texto colado(1).txt` is only a fragment of that first conversation. `Texto colado(3).txt` is an untrusted second-chat work log, not a source of approved decisions. Do not rely on its summaries or implementation claims unless independently verified against the first conversation and source code. Read `DECISIONS/PROJECT_DECISION_LEDGER.md`, `DOCUMENTATION/PROJECT_RECONCILIATION_AUDIT_2026-12-01.md` and `DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md` first.

## Skill discovery bootstrap

From the repository root, run:

```powershell
python scripts/sync_agent_skills.py --target codex --dry-run
python scripts/sync_agent_skills.py --target codex
```

Review dry-run output first. If a local destination conflict appears, stop and inspect it; do not use `--force` automatically.

## Skill authoring baseline

All 22 canonical Skills have completed static authoring review. The package-quality audit reports zero authoring gaps, and repository CI validates frontmatter, static package structure, scene-composition semantics, Phase B governance and Markdown formatting. Core Tests passed 93/93 on Windows and Ubuntu; Agent Skills Validation passed with 22 packages, 55 references and zero missing. This does not prove Codex discovery or invocation. Use `AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.1.md` and the coverage matrix as the current source of truth; do not restart Skill authoring or broad architectural research unless the audit finds a specific defect.

## Read-only first task

Do not edit, delete, rename, move or generate files in this first session.

Read:
- `AGENTS.md`
- `DECISIONS/PROJECT_DECISION_LEDGER.md`
- `DOCUMENTATION/PROJECT_RECONCILIATION_AUDIT_2026-12-01.md`
- `DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md`
- `README.md`
- `AGENT_SKILLS/README.md`
- `AGENT_SKILLS/SKILL_COMPLETION_STANDARD_v1.0.0.md`
- `AGENT_SKILLS/SKILL_COVERAGE_MATRIX_v1.0.0.md`
- `AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.1.md`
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

## First vertical slice — deferred until the user authorizes the Codex stage

The project has not yet transitioned to Codex. First complete the outstanding source-document and reference-study reconciliation recorded in the current audit. Do not begin implementation merely because this handoff exists. Once the user explicitly moves to Codex, recommend a small, testable scene path rather than a full episode:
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
