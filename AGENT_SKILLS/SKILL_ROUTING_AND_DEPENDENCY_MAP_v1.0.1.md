# Skill Routing and Dependency Map

**Version:** 1.0.1  
**Status:** Canonical orchestration reference  
**Scope:** Routing among the 22 portable Skills. This document defines when to load a Skill and which authority owns the resulting decision; it does not replace phase contracts.

## 1. Entry points

| User task / trigger | Primary Skill | Load next when needed | Do not use for |
|---|---|---|---|
| Start/resume an episode, broad documentary project, cross-phase request, status or handoff | `documentary-orchestrator` | Owning phase Skill, then relevant specialist | Overriding phase ownership |
| Topic, research, thesis, claims, chronology, script, narration, SEO | `phase-a-editorial` | `asset-research-and-rights` only for research/source support | Visual planning or changing approved audio downstream |
| Turn approved editorial package into scenes and visual plan | `phase-b-visual-intelligence` | Channel-specific direction, selector, model Skill, QC | Rewriting editorial truth |
| Global Dossiers episode intake/model lock | `documentary-orchestrator` → `visual-model-selector` | Exactly one of five `gd-*` Skills; lock created before topic discovery and verified in FASE B | Fern episodes |
| Fern reference analysis only | `fern-visual-direction` | Reference inventory and decision questions only; production modules blocked until user approves Fern identity | Global Dossiers model selector; any Fern production action |
| Audit scene plan or storyboard | `visual-planning-qc` | Relevant model/channel Skill, then `visual-revision` | Approving unsupported editorial claims |
| Find assets, verify provenance or rights | `asset-research-and-rights` | `phase-b-visual-intelligence` | Declaring legal clearance without evidence |
| Generate a still image | `image-generation` | `layer-extraction`, `visual-planning-qc` | Auto-approving generated output |
| Separate background/foreground layers | `layer-extraction` | `motion-design`, `remotion-composition` | Claiming native layers from a flattened source |
| Specify movement, camera or timing | `motion-design` | Model Skill, `remotion-composition`, `spatial-3d-production` | Inventing executable instructions from vague intent |
| Generate selective image-to-video clip | `generative-video` | `image-generation` prerequisite, `render-and-qc` | Unapproved base still or unsupported text-to-video |
| Build deterministic 2D/limited 2.5D composition | `remotion-composition` | `render-and-qc` | Claiming true 3D from flat transforms |
| Build real 3D or qualified 2.5D scene | `spatial-3d-production` | Model Skill, `render-and-qc` | Claiming untested local engine capability |
| Execute approved B→C delivery | `phase-c-execution` | `render-and-qc` | Altering approved scene meaning or narration |
| Inspect render/mux/QC | `render-and-qc` | `visual-revision` only through an authorized B revision | Changing editorial or visual approvals itself |
| Translate natural-language correction into bounded changes | `visual-revision` | `visual-planning-qc`, owning phase approval | Unapproved scope expansion |
| Install/synchronize or inspect agent platform | `agent-platform-setup` | `documentary-orchestrator` | Exporting credentials or forcing overwrite |

## 2. Authority and routing order

1. Identify the requested outcome and owning phase from `AGENTS.md`.
2. Start with `documentary-orchestrator` only when the task crosses phases, is broad/ambiguous, or asks for project routing/status.
3. Load the phase Skill that owns the requested work.
4. Load only the channel/model Skill that applies:
   - Global Dossiers: selector → one locked model Skill.
   - Fern: reference-only Skill; stop all production until visual identity is defined and approved.
5. Load production specialist Skills only for a concrete subtask.
6. Run the relevant QC Skill before handoff/approval.
7. If a required input, approval, source or capability is absent, stop and create a query to the owning phase rather than improvising.

## 3. Standard dependency flows

### A. Approved editorial package → visual plan

`phase-a-editorial` (approved output) → `phase-b-visual-intelligence` → channel direction:
- Global Dossiers: `visual-model-selector` → one `gd-*` Skill
- Fern: `fern-visual-direction` for reference analysis only; production is blocked pending identity approval.
→ `asset-research-and-rights` as needed → `visual-planning-qc` → approved B→C handoff.

### B. Still asset → layered composition

`image-generation` → human still approval → optional `layer-extraction` → `motion-design` → `remotion-composition` or `spatial-3d-production` → `render-and-qc`.

Image approval and animation approval are separate. Generative video must not bypass the approved base-image gate.

### C. Approved B→C package → render

`phase-c-execution` → active contract importer/preflight → asset/hash verification → measured audio/timeline → capability gate → selected composition/animation Skills → render/mux → `render-and-qc` → technical report and human review.

### D. Revision loop

QC defect → identify whether editorial, visual, asset, or technical authority owns it → query/route to that phase → `visual-revision` for bounded approved change → new version/preview → repeat relevant QC. Never let a technical correction silently alter editorial truth.

## 4. Required handoff envelope

Whenever one Skill hands work to another, pass:
- episode ID and channel ID;
- owning phase and requested outcome;
- source artifact paths, versions and SHA-256 hashes where available;
- relevant schema/contract version;
- approval state and approver reference;
- unresolved questions, risks and constraints;
- requested output artifact and acceptance criteria.

Do not pass only a prose summary when a structured artifact exists. Preserve original inputs and unknown fields.

## 5. Conflict and stop rules

- FASE A controls editorial truth and approved narration.
- FASE B controls visual meaning, model/channel grammar and visual approval.
- FASE C controls execution, engine choice and technical QC.
- CORE controls shared contracts, state and traceability.
- A downstream Skill may report a defect but cannot silently revise an upstream approval.
- No provider switch, credit spend, account connection, publishing action or destructive file operation without required authorization.
- If two Skills disagree, follow phase/channel authority and record the conflict; do not average incompatible rules.

## 6. Standardized envelope

Every Skill-to-Skill transfer uses `SKILL_HANDOFF_CONTRACT_v1.0.0.md` and `TOOL_CONTRACTS/schemas/skill-handoff.schema.json`. The validator `scripts/validate_skill_handoff.py` checks required fields, source hashes, approval gates, blocked/query-required state and channel boundaries. It wraps authoritative A→B/B→C artifacts; it does not replace their importers.

## 7. Validation boundary

This map is an authored routing standard. The static CI suite validates repository artifacts and selected contracts; it does not yet prove that a specific agent automatically selects the correct Skill. Runtime discovery and multi-Skill orchestration are reserved for the final agent-runtime stage.
