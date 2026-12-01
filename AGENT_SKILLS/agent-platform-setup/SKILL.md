---
name: agent-platform-setup
description: Prepares a supported coding-agent environment to consume canonical DOCUMENTARY_CHANNELS Skills and tool contracts without duplicating project logic or exposing credentials. Use when setting up Codex, Claude Code, Antigravity or another compatible agent.
---

# Agent Platform Setup

## Purpose

Connect an agent environment to the canonical repository while preserving portability. The agent is an operator; it must not become the owner of project knowledge or execution contracts.

## Preconditions

- Repository is cloned or accessible in the target workspace.
- User explicitly authorizes any account connection, MCP server, browser session or local service.
- Current official platform documentation is available for the exact product/version.
- No credentials need to be committed.

## Workflow

1. Read root `AGENTS.md`, `AGENT_SKILLS/README.md`, the platform adapter and tool contract documentation.
2. Verify current official documentation for the agent's project instructions, Skill discovery, MCP configuration, approval controls and filesystem access.
3. Identify the native Skill discovery path for the exact version. Do not infer it from another agent or an old release.
4. Expose canonical `AGENT_SKILLS/` packages through a documented installer, symlink or copy mechanism. Do not maintain edited duplicates.
5. Confirm that project instructions point to canonical repository documents and do not override channel/phase authority.
6. Configure only the MCP servers the user requests. Review repository/source, license, maintenance, tool schemas, requested permissions and authentication method.
7. Keep tokens, cookies, browser profiles and local credentials outside Git and outside generated logs.
8. Run a harmless discovery test: ask the agent to list the canonical Skills and summarize one without editing project files.
9. Run a non-destructive tool capability test, if a tool is configured.
10. Record agent name/version, OS, discovery method, MCP server versions, tested operations, limitations and date.
11. Mark compatibility only at the evidence level actually demonstrated.

## Google Flow connection

Treat browser-controlled Flow MCP servers as unofficial UI automation unless Google publishes an official supported interface. Use only after explicit user authorization. Never export cookies or credentials. Verify account quota and cost before generation. Stop on UI/auth changes rather than retrying indefinitely.

## Portability tests

A setup is portable only if:
- canonical Skill files remain the single source;
- the same phase contracts and tool schemas are consumed;
- platform-specific config contains no duplicated editorial/visual logic;
- another supported agent can discover the same Skills;
- switching agent does not change episode data, approvals, visual model lock or output contracts.

## Output

Create a platform setup report with product/version, OS, repository commit, Skill discovery path, skills discovered, MCP providers, exact operations tested, credentials-handling confirmation, failures and unresolved limitations.

Do not claim setup success until discovery and tool tests have actually passed.

## Validation and acceptance

For each target platform, record product/version, repository commit, native discovery path, synchronization command, discovered Skill names, invocation result and any platform-specific exclusions. A static copy is not a discovery test. Do not report a platform as supported until at least one canonical Skill has been discovered and invoked in a controlled task.

## Example and failure handling

Example: run the Codex sync in dry-run mode, inspect conflicts, synchronize without force, then ask Codex to identify and invoke the documentary-orchestrator Skill on a read-only fixture. Acceptance requires the expected Skill name, correct repository references and a concise phase-routing result without modifying files. Stop if local files would be overwritten, a platform's discovery rules differ from the documented path, or authentication/permissions are unclear. Never export cookies or credentials to the repository.
