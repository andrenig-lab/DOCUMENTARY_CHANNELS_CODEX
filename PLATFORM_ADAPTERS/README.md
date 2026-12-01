# Agent Platform Adapters

Platform adapters are thin integration layers. They expose the canonical DOCUMENTARY_CHANNELS instructions, skills and tool contracts inside a specific agent environment.

## Supported targets (planned)

- [Codex](CODEX.md)
- [Claude Code](CLAUDE_CODE.md)
- [Antigravity](ANTIGRAVITY.md)
- Other agents that can read repository files and invoke local tools or MCP

## Adapter responsibilities

1. Explain how the agent discovers project instructions.
2. Expose or install canonical skills without forking their content.
3. Register only the MCP servers the user explicitly configures.
4. Map tool-contract capabilities to actual MCP/CLI operations.
5. Document authentication and permissions without storing secrets.
6. Provide a capability self-test and report unsupported operations.
7. Keep user-specific paths and machine configuration outside the shared repository.

## Non-goals

- No agent-specific business logic in canonical skills.
- No provider credentials, cookies, browser profiles or API tokens in Git.
- No claim of compatibility until tested on the named product/version.
- No requirement that every agent support identical MCP operations.

## Initial handoff

The first Codex session should:
1. Read root `AGENTS.md`.
2. Read `AGENT_SKILLS/README.md` and `ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md`.
3. Inspect existing Core and Phase C code before proposing changes.
4. Produce a read-only repository audit first.
5. Report current tests, missing visual-model manuals, missing skill packages and provider integration gaps.
6. Implement one vertical slice only after the audit is reviewed: a single scene from visual plan through image assets, layered composition, preview and QC.

Claude Code and Antigravity adapters will be documented and validated separately. The portable knowledge remains canonical in this repository.
