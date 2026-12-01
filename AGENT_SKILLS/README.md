# Portable Agent Skills

**Status:** Architecture baseline v1.0.2  
**Purpose:** One reusable body of documentary-production expertise that can be loaded by multiple agent environments without binding the project to one vendor.

## 1. Skill package format

Canonical packages live under `AGENT_SKILLS/<skill-name>/`:

```
<skill-name>/
  SKILL.md
  references/   # optional
  scripts/      # optional deterministic helpers
  assets/       # optional templates/examples
```

Each `SKILL.md` uses frontmatter with `name` and `description`. Main instructions should stay focused; detailed references are loaded only when needed.

## 2. Layer model

1. Root `AGENTS.md`: durable project operating rules.
2. `AGENT_SKILLS/`: portable task procedures.
3. Channel/phase knowledge: authoritative manuals and contracts.
4. `TOOL_CONTRACTS/`: provider-neutral capability interfaces and schemas.
5. Provider implementations: MCP, CLI, Python packages and APIs.
6. `PLATFORM_ADAPTERS/`: thin setup/discovery instructions for individual agents.

Do not duplicate canonical skill text into platform-specific files. Platform files should point to or install the canonical packages.

## 3. Skills currently present

| Skill | Scope | Status |
|---|---|---|
| `documentary-orchestrator` | Route work, enforce phase authority, track gates/handoffs | Initial specification |
| `phase-a-editorial` | Editorial package, research, claims, script, narration and SEO | Initial specification |
| `phase-b-visual-intelligence` | Narration-led visual planning and B→C preparation | Initial specification |
| `visual-planning-qc` | FASE B visual coverage, accuracy, approvals and handoff QC | Initial specification |
| `visual-revision` | Natural-language corrections to scene/layer parameters and previews | Initial specification |
| `visual-model-selector` | Global Dossiers five-model selection/lock | Initial specification |
| `fern-visual-direction` | Fern episode-specific direction using four visual families | Initial specification |
| `gd-archival-investigation` | Global Dossiers archival investigation grammar | Initial specification |
| `gd-cartographic-editorial` | Global Dossiers cartographic grammar | Initial specification |
| `gd-paper-collage-documentary` | Global Dossiers paper collage grammar | Initial specification |
| `gd-mixed-media-motion-graphics` | Global Dossiers mixed media and Flat Vector 2D module | Initial specification |
| `gd-cinematic-paper-diorama` | Global Dossiers miniature spatial diorama grammar | Initial specification |
| `image-generation` | Provider-neutral still-image generation and review | Initial specification |
| `asset-research-and-rights` | Asset discovery, source provenance and rights | Initial specification |
| `layer-extraction` | Segmentation, alpha masks, cutouts and edge QC | Initial specification |
| `motion-design` | Engine-neutral motion specifications | Initial specification |
| `remotion-composition` | Deterministic 2D/limited 2.5D composition | Initial specification |
| `spatial-3d-production` | True 3D and explicitly scoped 2.5D production | Initial specification |
| `generative-video` | Selective image-to-video generation | Initial specification |
| `phase-c-execution` | Technical execution, render and QC | Initial specification |
| `render-and-qc` | Render, mux, media inspection and QC reporting | Initial specification |
| `agent-platform-setup` | Portable Skill discovery and MCP/platform setup | Initial specification |

"Initial specification" means the workflow has been authored but the skill has not yet passed the full completion gate below or been runtime-tested in an agent.

## 4. Remaining planned skills

- channel-specific editorial subskills where source material justifies them;
- asset packaging and B→C delivery tooling, if not already covered by the current Phase C implementation.

## 5. Required Skill contract

Every skill must define:
- purpose and activation conditions;
- explicit exclusions and phase authority;
- required inputs and schema/version;
- authoritative references;
- ordered procedure and decision points;
- tool requirements expressed by capability, not vendor-specific name;
- expected outputs and artifact locations;
- validation and acceptance criteria;
- error handling, retries and escalation;
- cost/credit and rights controls where relevant;
- examples and tests/fixtures where applicable.

## 6. Portability

Canonical skill sources live here. A later installer may expose them in each agent's native discovery path. The installer must be idempotent, preserve local user changes, report conflicts and never copy credentials.

Do not assume identical discovery semantics across products or versions. Verify each target's current documentation and run a discovery test before claiming compatibility.

## 7. MCP and tool integration

Skills request capabilities such as `image.generate`, `image.segment`, `asset.store`, `video.generate`, `composition.preview` and `render.execute`. Tool contracts define inputs, outputs, errors, cost behavior and capability evidence. MCP/CLI/API adapters implement those contracts.

MCP is optional per capability. A local script may be better for deterministic processing. Provider adapters must declare exact supported and unsupported operations.

## 8. Completion gates

A skill is complete only when:
1. Contract and references are reviewed.
2. Inputs/outputs are versioned.
3. At least one valid example exists.
4. Acceptance checks are defined.
5. Tool capability dependencies are declared.
6. Portability assumptions are documented.
7. Tests or a documented manual validation plan exist.
8. No unsupported provider compatibility claims remain.
9. The skill is discoverable in at least one target agent and its invocation has been tested.

Current skills are authored baselines, not yet runtime-homologated.
