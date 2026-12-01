# Portable Agent Skills

**Status:** Architecture baseline v1.0.4  
**Purpose:** One integrated documentary-production workflow, exposed through one central user-facing Skill and implemented internally through portable specialist Skills, without binding the project to one vendor.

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
| `documentary-orchestrator` | Single user-facing workflow from new-episode intake to final MP4; routes specialist Skills internally | Authored; static gate passed; runtime pending |
| `phase-a-editorial` | Editorial package, research, claims, script, narration and SEO | Authored; static gate passed; runtime pending |
| `phase-b-visual-intelligence` | Narration-led visual planning and B→C preparation | Authored; static gate passed; runtime pending |
| `visual-planning-qc` | FASE B visual coverage, accuracy, approvals and handoff QC | Authored; static gate passed; runtime pending |
| `visual-revision` | Natural-language corrections to scene/layer parameters and previews | Authored; static gate passed; runtime pending |
| `visual-model-selector` | Global Dossiers five-model selection/lock | Authored; static gate passed; runtime pending |
| `fern-visual-direction` | Fern reference analysis only; production blocked until visual identity approval | Authored; static gate passed; runtime pending |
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

All 22 Skills have passed the static authoring gate. Runtime discovery and invocation in a target agent remain pending.

## Latest static validation

- Agent Skills Validation #496: PASS on Skills head cad6c54589baf34c20d23783e50a46f9a4b7a982 (22 packages, 0 authoring gaps, 63 references, 0 missing).
- 22/22 Skill packages passed metadata validation.
- Package authoring audit: 0 gaps.
- Reference integrity (last CI-tested Skills head cad6c54589baf34c20d23783e50a46f9a4b7a982): 63 references, 0 missing.
- Structured visual-spec checks passed on Windows and Ubuntu; Phase B homologation audit passed.
- Runtime invocation in Codex, local Windows/GPU execution and real episode production remain unverified.

## 5. Additional Skill policy

Do not create more Skills merely to increase modularity. The central orchestrator is the only user-facing entry point; the current specialist Skills are internal modules. Add another Skill only when a real responsibility boundary requires an independently reusable procedure. Asset packaging and the Vox B→C Exporter v1.1.0 already have specifications/implementation; runtime invocation and real-episode validation remain separate pending gates.

## 6. Required Skill contract

Every Skill must satisfy the [Skill Completion Standard](SKILL_COMPLETION_STANDARD_v1.0.0.md). The [Coverage Matrix](SKILL_COVERAGE_MATRIX_v1.0.3.md) records the audited status and remaining runtime/integration gates.

## 7. Portability and completion gates

Do not assume identical discovery semantics across products or versions. Verify the named product/version and test discovery.

Static authoring is complete when references and I/O are versioned, examples and acceptance checks exist, tool dependencies and portability assumptions are documented, and deterministic package checks pass. Runtime validation is a separate gate: a Skill is runtime-tested only after a target agent discovers and invokes it successfully.

Current Skills are statically validated authored specifications, not yet runtime-homologated.


## 8. Skill-to-Skill handoffs

All Skills use the versioned [Skill Handoff Contract](SKILL_HANDOFF_CONTRACT_v1.0.0.md) for structured transfers. Its JSON Schema and deterministic validator enforce phase approvals, blocked/query-required behavior, source artifact references and channel boundaries. These checks are contract simulations, not agent runtime tests.

## 9. Static quality gate

Run:

```powershell
python scripts/validate_agent_skills.py --root .
python scripts/validate_skill_packages.py --root .
python scripts/validate_skill_references.py --root .
python -m unittest discover -s tests -p "test_*skill*.py" -v
```

The package audit blocks malformed frontmatter and reports missing authoring sections; the reference audit verifies repository-root file paths cited by canonical Skills. The Phase B homologation audit also checks repository-wide Markdown formatting. A passing static audit does not mean every gap is closed and does not prove runtime discovery/invocation. Use the coverage matrix as the source of static audit evidence and remaining runtime/integration gates.
