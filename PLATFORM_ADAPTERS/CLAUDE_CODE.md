# Claude Code Platform Adapter

**Status:** Setup specification; official skill-discovery path documented, runtime setup still pending.

## Canonical project sources

Use root `AGENTS.md`, canonical `AGENT_SKILLS/`, `TOOL_CONTRACTS/`, phase contracts and channel manuals. Do not fork Skill text into Claude-specific instructions.

## Native Skill discovery

Current Claude Code documentation lists project Skills under `.claude/skills/` and personal Skills under `~/.claude/skills/`.

From the repository root, expose the canonical packages using:

```powershell
python scripts/sync_agent_skills.py --target claude-code --dry-run
python scripts/sync_agent_skills.py --target claude-code
```

The sync tool writes `.claude/skills/`, tracks hashes and refuses to overwrite locally modified destination files unless `--force` is explicitly supplied.

Official reference: https://docs.anthropic.com/en/docs/claude-code/skills

## MCP and security

Verify current official MCP configuration documentation for the installed Claude Code version. Review each MCP server's source, license, permissions, authentication, requested scopes and actual schemas. Keep credentials outside Git.

## Portability rule

Claude Code is an execution environment, not the owner of documentary knowledge or production logic. Skills and tool contracts remain canonical in this repository.
