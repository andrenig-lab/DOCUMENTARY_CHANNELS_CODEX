# FASE B — Specification Completion and Codex Handoff Matrix

**Version:** 1.0.0  
**Purpose:** distinguish what can be specified/documented in this environment from what requires a real agent/tool/runtime test.

## 1. Authored here — documentation/specification baseline

| Area | Deliverable | Status |
|---|---|---|
| Phase responsibility | FASE B boundaries and A/B/C authority | Authored |
| Channel separation | Global Dossiers vs Fern governance | Authored from supplied references |
| Global Dossiers model catalog | Five full model manuals | Preserved |
| Flat Vector 2D | Internal Mixed Media module | Preserved |
| Composition | Master atlas + five model-specific atlases | Preserved |
| Visual Planning v2 | Workflow, scene dictionary, storyboard, continuity, camera/motion and QC | Preserved |
| Scene planning | Scene/storyboard/continuity/animation CSV templates | Preserved |
| Image lifecycle | Image-first generation, explicit still approval, independent animation approval | Specified |
| Asset governance | Asset manifest, provenance, rights, approval and N:N links | Specified; extended schema proposed |
| Tool abstraction | Provider-neutral tool request/result/capability schemas | Drafted |
| Scene composition | Engine-neutral scene/layer/motion schema with narration timing and independent approval states | Proposed, not active B→C contract |
| Structured visual execution specs | Per-scene layers/transforms/masks/depth, camera keyframes, transitions and text overlays with authority/placement | Schema, template, mapping, validator and tests authored; not a renderer or active B→C contract |
| Scene semantic validation | Design-time validator for temporal, model, layer-path and I2V approval invariants | Implemented and CI-tested; not active B→C gate |
| Skills | 22 canonical Skills across orchestration, FASE A/B/C, Fern, five Global Dossiers models and production tooling | Authored and statically validated; zero authoring gaps; runtime pending |
| Cross-agent | Codex/Claude Code/Antigravity adapter boundaries | Specified, not runtime-tested |
| Phase C awareness | Actual Pillow/FFmpeg capabilities and limits | Documented from supplied handoff |
| Static homologation audit | Model/Skill/atlas consistency, Fern separation, CSV minimum fields and JSON syntax | Implemented in `scripts/validate_phase_b_homologation.py`; CI-tested |

## 2. Requires Codex or another agent/runtime

| Area | Required work | Acceptance evidence |
|---|---|---|
| Skill discovery | Install canonical Skills into native agent discovery path | Agent can discover and invoke Skills |
| MCP provider selection | Review exact Google Flow MCP repository, license, code, permissions and UI behavior | Security review + pinned version |
| Flow automation | Submit a controlled image prompt, poll and download | Job ID, downloaded original, hash, usage evidence |
| Batch automation | Test multi-scene prompt batch and naming behavior | Scene IDs preserved; no mis-association |
| Image inspection | Validate aspect ratio, dimensions, image defects and prompt compliance | Machine report + human review |
| Layer extraction | Separate one background and two foreground elements | Alpha/mask verified and edge QC passed |
| Remotion | Build a deterministic 2D composition | Preview render + measured media properties |
| 2.5D | Validate layered parallax and occlusion | Camera move preview without false depth |
| Diorama 3D | Install/probe Blender or Three.js and build a minimal physical scene | Geometry, camera, lighting and render evidence |
| Generative video | Test one approved still with provider, quota/cost and clip limits | Approved input hash + output QC |
| B→C integration | Map proposed scene composition and extended asset manifest to active v1.1.0 contract | Field mapping + compatibility tests |
| Structured visual sidecar | Validate `planning/scene_visual_specs.json` against scene IDs, provenance and timing | Design-time validator; Phase C renderer adapter mapping remains pending |
| Real production | Execute a real approved episode on target Windows PC | Render, audio integrity and human QC |

## 3. Not complete merely because documented

- A Skill is not runtime-homologated until an agent discovers and invokes it.
- A provider adapter is not installed because its repository is listed.
- A free quota is not guaranteed because a provider has offered it historically.
- A scene-composition or structured visual-spec schema is not part of B→C v1.1.0 until adopted through a versioned contract change.
- A valid structured visual sidecar does not prove that an adapter can execute its layers, camera, transitions or text.
- Model catalog support is not proof of renderer fidelity.
- A passing preflight or synthetic render is not a production episode approval.

## 4. Recommended Codex sequence

1. Read-only repository audit and report.
2. Install/discover Skills and validate project instructions.
3. Review candidate Google Flow MCP and select only after user approval.
4. Run one controlled still-generation test.
5. Build one scene with background + two foreground assets.
6. Verify alpha/masks and compose in Remotion.
7. Add a natural-language revision loop (position/motion adjustment → preview → approval).
8. Validate the 2D/2.5D path for Mixed Media and Paper Collage.
9. Separately validate a true 3D Diorama path.
10. Integrate with active Phase C without deleting the Pillow/FFmpeg path.
11. Run a real episode only after B→C contract and user approval.

## 5. Completion definition for the current chat

The current chat can author and reconcile specifications, preserve source references, define contracts/schemas, write Skills and prepare the handoff. It cannot prove the user's local Flow login, Codex skill discovery, Windows dependencies, GPU support, image segmentation quality, Remotion/Blender runtime or final audiovisual quality without those tools and target environment.


## 6. Skill authoring completion — 2026-12-01

The canonical Skill authoring stage is complete for all 22 packages. See:
- `AGENT_SKILLS/SKILL_COMPLETION_STANDARD_v1.0.0.md`
- `AGENT_SKILLS/SKILL_COVERAGE_MATRIX_v1.0.0.md`
- `AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.0.md`

Latest static evidence: GitHub Actions [Agent Skills Validation #46580646063](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46580646063) passed on code/authority commit `f1c346373f216c5ca595fba4266ecdb7ef675d14`; package audit reports 22 packages and zero authoring gaps; 55/55 repository references cited by Skills resolve; structured visual-spec tests passed on Windows and Ubuntu; Phase B static homologation audit passed. Core Tests [#46580646003](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46580646003) passed 93/93 on Windows and Ubuntu, including the integrated synthetic A→B → Visual Planning → Vox exporter → B→C handoff test. Runtime discovery, provider integration and production homologation remain pending and are not part of the authoring-complete claim.
