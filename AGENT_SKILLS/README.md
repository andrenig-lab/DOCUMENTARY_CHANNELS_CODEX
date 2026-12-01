# Portable Agent Skills

**Status:** Architecture baseline v1.0.0  
**Purpose:** One reusable body of documentary-production expertise that can be loaded by multiple coding/agent environments without making the project dependent on one vendor.

## 1. Design rule

A Skill is a task-specific operating procedure, not the whole application and not a platform plugin. It explains when to activate, required inputs, authoritative references, workflow, outputs, validation and failure handling.

Use the open Agent Skills directory convention:

```
<skill-name>/
  SKILL.md
  references/
  scripts/        # optional, deterministic executable helpers
  assets/         # optional templates/examples
```

Each `SKILL.md` should contain frontmatter with at least `name` and `description`. Keep the main instruction concise; move large reference material into `references/` and load it only when needed.

## 2. Layer model

1. **Project operating contract:** root `AGENTS.md`; durable rules applying to all agents.
2. **Portable skills:** task-specific procedures under `AGENT_SKILLS/`.
3. **Knowledge/reference base:** channel manuals, phase contracts, visual model manuals, technical references.
4. **Tool contracts:** provider-neutral operations and data shapes.
5. **Tool providers:** MCP servers, local CLIs, Python packages and external APIs.
6. **Platform adapters:** thin setup/discovery instructions for Codex, Claude Code, Antigravity and future agents.

Do not duplicate the full skill text into platform-specific files. Platform files should point to canonical repository content or install/symlink/copy it using documented mechanisms.

## 3. Planned skill catalog

| Skill | Responsibility | Primary phase |
|---|---|---|
| `documentary-orchestrator` | Route work, enforce phase authority, track gates and handoffs | CORE |
| `phase-a-editorial` | Editorial package, research, claims, script, narration and SEO | A |
| `phase-b-visual-intelligence` | Interpret narration and create approved visual plans | B |
| `visual-model-selector` | Enforce one approved model per episode and load its manual | B |
| `archival-investigation` | Archival evidence-board visual grammar | B |
| `cartographic-editorial` | Map-centered visual grammar | B |
| `paper-collage-documentary` | Paper surfaces, cutouts, layered collage and shadows | B |
| `mixed-media-motion-graphics` | 2D vectors, typography, charts and motion graphics | B/C |
| `cinematic-paper-diorama` | Spatial paper sets, depth, lighting and camera grammar | B/C |
| `asset-research-and-rights` | Find, qualify, license and record asset provenance | B |
| `image-generation` | Plan and submit image-generation jobs through available providers | B/C |
| `layer-extraction` | Segmentation, alpha masks, cutouts and edge QC | C |
| `motion-design` | Convert approved motion intent into engine-neutral instructions | B/C |
| `remotion-composition` | Implement deterministic 2D/2.5D compositions | C |
| `spatial-3d-production` | Blender/Three.js or other verified 3D production paths | C |
| `generative-video` | Selectively generate motion clips when procedural motion is insufficient | C |
| `render-and-qc` | Render, mux, inspect, compare audio and report QC | C |
| `agent-platform-setup` | Install/discover skills and tools in supported agent environments | Operations |

This catalog is a planned scope, not a claim that all listed skills already exist.

## 4. Required Skill contract

Every skill must define:
- Purpose and activation conditions.
- Explicit exclusions and phase authority.
- Required inputs and their schema/version.
- Authoritative references to read.
- Ordered procedure and decision points.
- Tool requirements expressed by capability, not vendor-specific tool name.
- Expected outputs and artifact locations.
- Validation and acceptance criteria.
- Error handling, retries and escalation.
- Cost/credit and rights controls where relevant.
- Examples and tests/fixtures where applicable.

## 5. Portability and loading

Canonical skill sources live under `AGENT_SKILLS/`. A future installer may expose them in the native discovery path of each agent (for example `.agents/skills/` or a platform-specific skill directory). The installer must be idempotent, preserve local user changes, report conflicts and never copy credentials.

Do not assume identical skill discovery semantics across products or versions. Verify each target's current documentation and run a small discovery test before claiming compatibility.

## 6. MCP and tool integration

Skills request capabilities such as `image.generate`, `image.segment`, `asset.store`, `video.generate`, `composition.preview` and `render.execute`. A tool contract defines the input/output schema and safety/cost behavior. MCP/CLI/API adapters implement the contract for actual providers.

MCP is optional per capability. A local script may be the better implementation for deterministic processing. A provider adapter must declare which operations it supports and which are unsupported.

## 7. Completion gates

A skill is not complete merely because its Markdown exists. Completion requires:
1. Contract and references reviewed.
2. Inputs/outputs versioned.
3. At least one valid example.
4. Acceptance checks defined.
5. Tool capability dependencies declared.
6. Portability assumptions documented.
7. Tests or a documented manual validation plan.
8. No unsupported claims of provider compatibility.
