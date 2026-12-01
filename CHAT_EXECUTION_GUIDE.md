# DOCUMENTARY_CHANNELS — Chat Execution Guide

## What this package is

This is the complete tracked DOCUMENTARY_CHANNELS repository snapshot, including the central project entry point (`SKILL.md`), root operating contract (`AGENTS.md`), 22 internal Skill packages, phase knowledge, code, schemas, tests, references and documentation.

## Use in a chat that accepts project ZIP uploads

1. Attach the ZIP.
2. Send: **“Leia e execute a Skill raiz `SKILL.md` do projeto DOCUMENTARY_CHANNELS. Siga o fluxo de inicialização e não comece a escrever o roteiro antes de concluir a descoberta/seleção do tema e confirmar a duração.”**
3. The agent must inspect the archive and report any files it cannot read. The ZIP is project knowledge; attaching it does not itself install local software, grant access to the PC or connect external providers.

## Use with a coding agent that has the extracted workspace

Open the extracted repository as the workspace. Read `SKILL.md` and `AGENTS.md`. The 22 canonical internal Skills are under `AGENT_SKILLS/`.

To synchronize canonical Skills to native discovery paths, first run a dry-run from the repository root:

```powershell
python scripts/sync_agent_skills.py --target codex --dry-run
```

Then, only after reviewing the plan, run:

```powershell
python scripts/sync_agent_skills.py --target codex
```

For Claude Code use `--target claude-code`; for Antigravity use `--target antigravity`. The sync script does not install Python packages, FFmpeg, Blender, Remotion, GPU drivers or external services.

## Execution boundary

The repository includes the active project code and contracts. Actual rendering requires a compatible execution environment and the dependencies documented by Phase C. The current active Phase C baseline is Python/Pillow/FFmpeg; do not assume other engines or Google Flow automation are already integrated. Google Flow generation and local Windows/GPU execution require the relevant external account/device or a verified adapter.

## Release identity

The ZIP downloaded from GitHub is the source snapshot of the branch and commit identified in the release link supplied with it. Check that commit against the project handoff before using it as a production baseline.
