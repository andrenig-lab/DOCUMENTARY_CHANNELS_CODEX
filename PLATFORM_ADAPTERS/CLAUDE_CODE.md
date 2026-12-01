# Claude Code Platform Adapter

**Status:** Adapter specification only; not runtime-tested.

## Canonical project sources

Use the repository's root `AGENTS.md`, canonical `AGENT_SKILLS/`, `TOOL_CONTRACTS/`, phase contracts and channel manuals. Do not fork the Skill text into Claude-specific instructions.

## Setup policy

1. Verify the current Claude Code project instruction, Skill discovery and MCP configuration conventions from official Anthropic documentation at installation time.
2. Expose canonical Skills through the supported discovery path using a documented, idempotent installer or symlink strategy.
3. Keep any Claude-specific project instruction short and point back to canonical repository files.
4. Register MCP servers only after reviewing their code, license, permissions, authentication method and tool schemas.
5. Keep credentials and user-specific settings outside Git.
6. Run a discovery test and a non-destructive tool capability test before claiming compatibility.

## Portability rule

Claude Code is an execution environment, not the owner of documentary knowledge or production logic. Skills and tool contracts remain canonical in this repository.
