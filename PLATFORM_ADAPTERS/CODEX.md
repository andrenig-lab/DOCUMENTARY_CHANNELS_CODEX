# Codex Platform Adapter

**Status:** Setup specification only; not yet installed or runtime-tested.

## Canonical sources

Codex must read:
1. repository root `AGENTS.md`;
2. `AGENT_SKILLS/README.md`;
3. `ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md`;
4. `TOOL_CONTRACTS/README.md`;
5. phase and channel manuals relevant to the task.

Canonical Skills live under `AGENT_SKILLS/`. A later installer should expose these packages through Codex's supported skill discovery path without forking their content. Do not manually maintain a second copy of skill instructions.

## MCP policy

MCP server configuration is local/user-specific and must not contain credentials in Git. The user must explicitly authorize connecting a provider account, browser session or local service.

For Google Flow:
- treat browser/UI automation MCP as unofficial and replaceable;
- inspect repository, license, maintenance, requested permissions and code before installation;
- use a dedicated user-authorized browser profile if the user chooses;
- never read/export browser cookies or credentials;
- expose quota/cost estimates and require approval before generation batches;
- store generated assets in the episode workspace with hashes and provenance;
- if the UI changes or authentication fails, stop and report rather than repeatedly retrying.

## First-session procedure

1. Read canonical instructions and the relevant Skills.
2. Perform a read-only repository audit; do not modify files in the first pass.
3. Report architecture, current tests, current engine capability evidence, missing manuals, unimplemented adapters and outstanding production homologation.
4. Propose one small vertical slice for approval.
5. After approval, implement on a feature branch with tests and a preview artifact.
6. Never claim local Windows/GPU/Flow/Remotion capability without running the actual test on the user's machine or a clearly identified environment.

## Initial vertical slice recommendation

Implement one controlled scene for the currently selected Global Dossiers model or a user-selected test episode:
- consume a versioned scene plan;
- create or import one background and two foreground assets;
- verify image dimensions and alpha/mask status;
- build a deterministic Remotion composition;
- render a low-resolution preview;
- inspect output and report measured timing/quality;
- preserve narration/audio hash.

This is a proposed first implementation, not an assumption that all providers or renderers are already configured.
