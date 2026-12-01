# Antigravity Platform Adapter

**Status:** Setup specification; official skill-discovery path documented, runtime setup still pending.

## Canonical project sources

Use root `AGENTS.md`, canonical `AGENT_SKILLS/`, `TOOL_CONTRACTS/`, phase contracts and channel manuals. Do not maintain a second independent copy of Skill logic.

## Native Skill discovery

Current Google Antigravity documentation lists workspace Skills under `.agents/skills/`. The same sync command used by Codex exposes the canonical project Skills:

```powershell
python scripts/sync_agent_skills.py --target antigravity --dry-run
python scripts/sync_agent_skills.py --target antigravity
```

The sync tool writes `.agents/skills/`, tracks hashes and refuses to overwrite locally modified destination files unless `--force` is explicitly supplied.

Official reference: https://antigravity.google/docs/skills

Note: Antigravity App, IDE and CLI may have additional global discovery locations. This project uses workspace scope so Skills travel with the repository.

## MCP and security

Verify current official Antigravity MCP configuration documentation for the installed version. Register only MCP servers reviewed for code, license, permissions, authentication and actual tool schemas. Keep credentials, browser profiles and user-specific configuration outside Git.

## Portability rule

Antigravity is an interchangeable operator. Documentary knowledge, contracts, tool semantics and production code remain owned by DOCUMENTARY_CHANNELS.
