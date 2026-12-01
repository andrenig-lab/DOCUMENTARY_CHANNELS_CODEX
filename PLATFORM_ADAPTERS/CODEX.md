# Codex Platform Adapter

**Status:** Setup specification; official skill-discovery path documented, runtime setup still pending.

## Canonical sources

Codex must read:
1. repository root `AGENTS.md`;
2. `AGENT_SKILLS/README.md`;
3. `ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md`;
4. `TOOL_CONTRACTS/README.md`;
5. phase and channel manuals relevant to the task.

## Native Skill discovery

Current OpenAI Codex documentation lists repository skills under `.agents/skills/` and confirms Codex scans repository paths from the working directory to the repository root. It also supports symlinked skill folders.

Canonical project source remains `AGENT_SKILLS/`. To expose those packages to Codex without maintaining a second edited copy, run from the repository root:

```powershell
python scripts/sync_agent_skills.py --target codex --dry-run
python scripts/sync_agent_skills.py --target codex
```

This creates/synchronizes `.agents/skills/`. The sync tool records hashes and refuses to overwrite locally modified destination files unless `--force` is explicitly supplied. Inspect any conflict before forcing.

Official reference: https://developers.openai.com/codex/skills/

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
2. Run the Skill sync in dry-run mode, review its output, then sync.
3. Perform a read-only repository audit; do not modify project code in the first pass.
4. Report architecture, current tests, current engine capability evidence, missing manuals, unimplemented adapters and outstanding production homologation.
5. Propose one small vertical slice for approval.
6. After approval, implement on a feature branch with tests and a preview artifact.
7. Never claim local Windows/GPU/Flow/Remotion capability without running the actual test on the user's machine or a clearly identified environment.

## Initial vertical slice recommendation

Implement one controlled scene for the currently selected Global Dossiers model or a user-selected test episode:
- consume a versioned scene plan;
- use one image-generation provider only if configured and authorized;
- create/import one background and two foreground assets;
- verify format, dimensions, alpha/mask status and hashes;
- build a deterministic Remotion composition;
- render a low-resolution preview;
- inspect output and report measured timing/quality;
- preserve narration/audio hash.

This is a proposed first implementation, not an assumption that all providers or renderers are already configured.
