# ADR-001 — Portable Agent Execution

**Status:** Accepted architectural direction  
**Date:** 2026-12-01  
**Decision owner:** Project owner

## Context

DOCUMENTARY_CHANNELS will use coding agents to develop and operate a documentary-production factory. The project may use Codex, Claude Code, Antigravity or other compatible agents over time. It must not become dependent on one agent's proprietary functions, memory, MCP naming or workspace format.

## Decision

1. GitHub repository is the canonical source for code, contracts, schemas, Skills, manuals and decision records.
2. Agent Skills are authored in a portable package format under `AGENT_SKILLS/`.
3. Root `AGENTS.md` contains cross-agent project operating rules.
4. Tool operations are defined through provider-neutral, versioned contracts.
5. MCP, CLI, Python and APIs are interchangeable implementations of tool capabilities.
6. Platform adapters are thin and may expose the same canonical Skills through native discovery conventions.
7. Codex is the first planned implementation/test operator, not the architectural runtime dependency.
8. The five Global Dossiers visual models remain independent. Fern retains its own visual direction.
9. Existing Core and Phase C implementations must be audited and reused before new engines are built.

## Consequences

### Positive
- Switching agents does not require rewriting visual/editorial knowledge.
- Provider integrations can be replaced without changing phase logic.
- Deterministic local code remains usable outside any agent.
- Skills can be versioned, reviewed and tested with the repository.

### Costs
- Platform adapters and installers must be maintained and tested.
- Provider capability schemas and contracts require versioning.
- Some agents may not support identical Skill discovery or MCP features.
- Runtime compatibility must be verified per agent/version.

## Non-goals

- Guaranteeing every agent supports every MCP.
- Making Google Flow a mandatory provider.
- Making all animation generative.
- Replacing the existing Core or Production System.
- Claiming that a synthetic test proves visual quality or production readiness.

## Acceptance criteria

- Canonical Skills are discoverable by at least two agent environments without duplicated source text.
- The same tool contract can be mapped to at least two implementations or providers where available.
- Core workflows do not depend on Codex-specific function names.
- Switching agent does not alter episode contracts, visual model selection or approved artifacts.
