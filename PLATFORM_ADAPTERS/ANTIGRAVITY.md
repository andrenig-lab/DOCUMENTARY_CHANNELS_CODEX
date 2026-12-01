# Antigravity Platform Adapter

**Status:** Adapter specification only; not runtime-tested.

## Canonical project sources

Use the repository's root `AGENTS.md`, canonical `AGENT_SKILLS/`, `TOOL_CONTRACTS/`, phase contracts and channel manuals. Do not maintain a second independent copy of Skill logic.

## Setup policy

1. Verify the current Antigravity workspace instruction, Agent Skills discovery and MCP configuration conventions from official Google documentation at installation time.
2. Expose canonical Skills through the supported workspace discovery path using an idempotent installer or symlink strategy.
3. Keep workspace-specific instructions short and point to canonical repository files.
4. Register MCP servers only after reviewing source code, license, permissions, authentication and actual tool schemas.
5. Keep credentials, browser profiles and user-specific configuration outside Git.
6. Run a discovery test and a non-destructive capability test before claiming compatibility.

## Portability rule

Antigravity is an interchangeable operator. Documentary knowledge, contracts, tool semantics and production code remain owned by DOCUMENTARY_CHANNELS.
