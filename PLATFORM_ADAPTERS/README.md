# Agent Platform Adapters

Platform adapters are thin integration layers. They expose the canonical DOCUMENTARY_CHANNELS instructions, Skills and tool contracts inside a specific agent environment.

## Supported targets

- [Codex](CODEX.md) — repository Skill discovery: `.agents/skills/`.
- [Claude Code](CLAUDE_CODE.md) — project Skill discovery: `.claude/skills/`.
- [Antigravity](ANTIGRAVITY.md) — workspace Skill discovery: `.agents/skills/`.
- Other agents that can read repository files and invoke local tools or MCP.

## Canonical source and sync

Canonical Skill content lives under `AGENT_SKILLS/`. Use `scripts/sync_agent_skills.py` to expose the same packages in the target agent's native directory. The sync tool uses file hashes, preserves local modifications and reports conflicts. Do not edit the synchronized copies as a separate source of truth.

Examples:
```powershell
python scripts/sync_agent_skills.py --target codex --dry-run
python scripts/sync_agent_skills.py --target claude-code --dry-run
python scripts/sync_agent_skills.py --target antigravity --dry-run
```

## Adapter responsibilities

1. Explain native project-instruction and Skill discovery.
2. Expose canonical Skills without forking their content.
3. Register only MCP servers the user explicitly configures.
4. Map tool-contract capabilities to actual MCP/CLI operations.
5. Document authentication and permissions without storing secrets.
6. Provide capability self-tests and report unsupported operations.
7. Keep user-specific paths and machine configuration outside the shared repository.

## Non-goals

- No agent-specific business logic in canonical Skills.
- No provider credentials, cookies, browser profiles or API tokens in Git.
- No compatibility claim until the named product/version is tested.
- No assumption that all agents expose identical MCP operations.
