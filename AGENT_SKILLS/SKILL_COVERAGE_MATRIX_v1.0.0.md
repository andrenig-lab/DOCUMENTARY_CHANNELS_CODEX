# Canonical Skill Coverage and Completion Matrix

**Version:** 1.0.0  
**Baseline:** branch `architecture/portable-agent-skills`, commit before this matrix was added: `5746ea28f4eb3074f8af063f1f3423a02ed98e99`.

This is an honest authoring audit, not a claim of runtime or production homologation. The shared completion requirements are defined in [Agent Skill Completion Standard](SKILL_COMPLETION_STANDARD_v1.0.0.md).

| Skill | Domain | Current authored strengths | Required completion focus | Current status |
|---|---|---|---|---|
| documentary-orchestrator | Cross-phase routing | Authority, gates, inputs, outputs, failure | Add explicit examples, acceptance fixture and event/traceability evidence | AUTHORED |
| phase-a-editorial | Editorial | Authority, integrity, narration, SEO, gate | Add source/claim acceptance fixture and explicit recovery/test evidence | AUTHORED |
| phase-b-visual-intelligence | Visual intelligence | Channel rules, workflow, assets, motion, acceptance | Add complete sample scene/manifest and validation fixture | AUTHORED |
| phase-c-execution | Technical execution | Preconditions, workflow, capabilities, QC, failure | Add executable fixture/report contract and engine capability evidence format | AUTHORED |
| fern-visual-direction | Fern visual direction | Source playbook, evidence labels, scene procedure | Add sample scene output and review acceptance checklist | AUTHORED |
| visual-model-selector | Global Dossiers model lock | Five IDs, lock, reopening, channel exclusion | Add validation and example; fixed malformed newline during this stage | AUTHORED |
| gd-archival-investigation | Model-specific | Direction, motion, evidence, acceptance | Add explicit inputs, output record, rejection examples and test fixture | AUTHORED |
| gd-cartographic-editorial | Model-specific | Direction, motion, integrity, acceptance | Add explicit inputs, output record, rejection examples and test fixture | AUTHORED |
| gd-paper-collage-documentary | Model-specific | Direction, layers, motion, acceptance | Add explicit inputs, output record, rejection examples and test fixture | AUTHORED |
| gd-mixed-media-motion-graphics | Model-specific | Direction, Flat Vector module, procedural motion, integrity | Add explicit inputs, output record, rejection examples and test fixture | AUTHORED |
| gd-cinematic-paper-diorama | Model-specific | Direction, honest depth modes, motion, acceptance | Add explicit inputs, output record, rejection examples and test fixture | AUTHORED |
| image-generation | Asset generation | Preconditions, provider neutrality, Flow limits, output, failure | Add provider adapter request/result example and fixture contract | AUTHORED |
| asset-research-and-rights | Research/rights | Asset classes, workflow, prohibited cases | Add rights evidence schema, status transitions and example | AUTHORED |
| layer-extraction | Layer processing | Preconditions, workflow, alpha/mask constraints | Add measurable edge/alpha acceptance tests and output manifest example | AUTHORED |
| motion-design | Motion planning | Per-scene motion spec, method selection, rules | Add concrete motion-spec example and anti-pattern tests | AUTHORED |
| generative-video | Optional video generation | Preconditions, channel restrictions, cost/provider caution | Add base-image/hash acceptance example and failure/retry test | AUTHORED |
| remotion-composition | Composition | Preconditions, workflow, capability limits, failure | Add minimal composition fixture, render evidence and audio immutability test | AUTHORED |
| spatial-3d-production | 2.5D/3D | Mode distinction, workflow, performance | Add minimum scene acceptance fixture and verified renderer evidence format | AUTHORED |
| visual-planning-qc | Visual plan review | Audit dimensions, severity, decision | Add sample defect report and pass/fail fixture | AUTHORED |
| visual-revision | Natural-language revisions | Workflow, constraints, translation examples | Add before/after revision fixture and approval/version behavior | AUTHORED |
| render-and-qc | Render/QC | Workflow, report, failure | Add measurable report schema and sample QC fixture | AUTHORED |
| agent-platform-setup | Agent portability | Preconditions, Flow caution, portability tests | Add versioned discovery checks per platform; runtime remains pending | AUTHORED |

## Summary

- 22 canonical Skill packages are present.
- The existing metadata validator checks frontmatter and duplicate names; it does not prove operational completeness.
- The repository contains strong phase-specific procedures, but many Skills still need examples, acceptance fixtures and explicit output evidence.
- This matrix defines the remaining authoring work before static completion. Runtime discovery/invocation is a separate gate and is intentionally reserved for the final Codex stage.

## Next authoring sequence

1. Standardize machine-readable Skill metadata and references.
2. Add examples and acceptance fixtures, starting with the high-dependency Skills: orchestrator, FASE B, image generation, layer extraction, Remotion composition and render/QC.
3. Complete model-specific acceptance examples without collapsing the five models into one generic style.
4. Complete Fern-specific examples from the Fern reference playbook.
5. Add deterministic cross-Skill consistency tests and run CI.
6. Only then prepare the Codex runtime-validation stage.
