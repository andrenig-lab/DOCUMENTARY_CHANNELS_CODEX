# Portable Agent Skills

**Status:** Architecture baseline v1.0.4  
**Purpose:** One reusable body of documentary-production expertise loaded by multiple agent environments without binding the project to one vendor.

## 1. Canonical source and native discovery

Canonical packages live under `AGENT_SKILLS/<skill-name>/`. This is the single source of truth.

Native discovery paths:
- Codex: `.agents/skills/`
- Antigravity workspace: `.agents/skills/`
- Claude Code project: `.claude/skills/`

Use `python scripts/sync_agent_skills.py --target <codex|antigravity|claude-code>` to synchronize canonical packages. Run with `--dry-run` first. The sync tool tracks SHA-256 hashes and refuses to overwrite locally modified destination files unless `--force` is explicitly supplied.

Official references:
- Codex: https://developers.openai.com/codex/skills/
- Antigravity: https://antigravity.google/docs/skills
- Claude Code: https://docs.anthropic.com/en/docs/claude-code/skills

## 2. Skill package format

```
<skill-name>/
  SKILL.md
  references/   # optional
  scripts/      # optional deterministic helpers
  assets/       # optional templates/examples
```

Each `SKILL.md` uses YAML frontmatter with `name` and `description`. Main instructions should stay focused; detailed references are loaded only when needed.

## 3. Layer model

1. Root `AGENTS.md`: durable project operating rules.
2. `AGENT_SKILLS/`: portable task procedures and canonical source.
3. Channel/phase knowledge: authoritative manuals and contracts.
4. `TOOL_CONTRACTS/`: provider-neutral capability interfaces and schemas.
5. Provider implementations: MCP, CLI, Python packages and APIs.
6. `PLATFORM_ADAPTERS/`: thin setup/discovery instructions for individual agents.

Do not duplicate canonical Skill text into manually maintained platform-specific files.

## 4. Skills currently present

| Skill | Scope | Status |
|---|---|---|
| `documentary-orchestrator` | Route work, enforce phase authority, track gates/handoffs | Authored; static gate passed; runtime pending |
| `phase-a-editorial` | Editorial package, research, claims, script, narration and SEO | Authored; static gate passed; runtime pending |
| `phase-b-visual-intelligence` | Narration-led visual planning and B→C preparation | Authored; static gate passed; runtime pending |
| `visual-planning-qc` | FASE B visual coverage, accuracy, approvals and handoff QC | Authored; static gate passed; runtime pending |
| `visual-revision` | Natural-language corrections to scene/layer parameters and previews | Authored; static gate passed; runtime pending |
| `visual-model-selector` | Global Dossiers five-model selection/lock | Authored; static gate passed; runtime pending |
| `fern-visual-direction` | Fern episode-specific direction using four visual families | Authored; static gate passed; runtime pending |
| `gd-archival-investigation` | Global Dossiers archival investigation grammar | Authored; static gate passed; runtime pending |
| `gd-cartographic-editorial` | Global Dossiers cartographic grammar | Authored; static gate passed; runtime pending |
| `gd-paper-collage-documentary` | Global Dossiers paper collage grammar | Authored; static gate passed; runtime pending |
| `gd-mixed-media-motion-graphics` | Global Dossiers mixed media and Flat Vector 2D module | Authored; static gate passed; runtime pending |
| `gd-cinematic-paper-diorama` | Global Dossiers miniature spatial diorama grammar | Authored; static gate passed; runtime pending |
| `image-generation` | Provider-neutral still-image generation and review | Authored; static gate passed; runtime pending |
| `asset-research-and-rights` | Asset discovery, source provenance and rights | Authored; static gate passed; runtime pending |
| `layer-extraction` | Segmentation, alpha masks, cutouts and edge QC | Authored; static gate passed; runtime pending |
| `motion-design` | Engine-neutral motion specifications | Authored; static gate passed; runtime pending |
| `remotion-composition` | Deterministic 2D/limited 2.5D composition | Authored; static gate passed; runtime pending |
| `spatial-3d-production` | True 3D and explicitly scoped 2.5D production | Authored; static gate passed; runtime pending |
| `generative-video` | Selective image-to-video generation | Authored; static gate passed; runtime pending |
| `phase-c-execution` | Technical execution, render and QC | Authored; static gate passed; runtime pending |
| `render-and-qc` | Render, mux, media inspection and QC reporting | Authored; static gate passed; runtime pending |
| `agent-platform-setup` | Portable Skill discovery and MCP/platform setup | Authored; static gate passed; runtime pending |

"Initial specification" means the workflow has been authored but the Skill has not yet passed the full completion gate below or been runtime-tested in an agent.

## 5. Remaining planned skills

- channel-specific editorial subskills where source material justifies them;
- asset packaging and B→C delivery tooling, if not already covered by the current Phase C implementation.

## 6. Required Skill contract

Every Skill must satisfy the [Skill Completion Standard](SKILL_COMPLETION_STANDARD_v1.0.0.md). The [Coverage Matrix](SKILL_COVERAGE_MATRIX_v1.0.0.md) records the current authored strengths and the remaining per-Skill authoring gaps.

## 7. Portability and completion gates

Do not assume identical discovery semantics across products or versions. Verify the named product/version and test discovery.

A Skill is complete only when its references and I/O are versioned, an example and acceptance checks exist, tool dependencies are declared, portability assumptions are documented, tests/manual validation exist and the Skill has been discovered and invoked in at least one target agent.

Current Skills are statically validated authored specifications, not yet runtime-homologated.


## 7. Static quality gate

Run:

```powershell
python scripts/validate_agent_skills.py --root .
python scripts/validate_skill_packages.py --root .
python -m unittest discover -s tests -p "test_*skill*.py" -v
```

The package audit blocks malformed frontmatter and literal escaped newlines, and reports authoring gaps for acceptance, failure handling and examples. A passing static audit does not mean every gap is closed and does not prove runtime discovery/invocation. Use the coverage matrix as the source of remaining authoring work.
