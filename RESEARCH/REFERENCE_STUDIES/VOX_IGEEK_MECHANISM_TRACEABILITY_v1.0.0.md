# VOX + AI GEEK — Mechanism Traceability Audit v1.0.0

**Audit date:** 2026-12-01  
**Purpose:** trace reusable mechanisms from the Vox and AI GEEK source materials to their current owner Skills, contracts, schemas, adapters and tests.  
**Authority:** this is an evidence/ownership audit, not a new approval to copy source code or tools.

## 1. Source packages inspected

### Vox
- `VOX_LAB_HANDOFF_EDITABLE_DOCUMENTS.zip` — SHA-256 `4d364b52535031706bf057cd9cb045177f534bb1ae8e8d925741138ad7e64bba`.
- `VOX_CANONICAL_MODEL_GOVERNANCE_v1.0.0.zip` — SHA-256 `b3ca28686c9be655d73efd88d5e85ae1aca59b13aaf932933b86087b1deb2af1`.
- `VOX_PROMPT_CONSOLIDATION_v1.1.0.zip` — SHA-256 `2fd3432acd85acdde4b817d5f4f503d739ded7058905420c0d9f0e4574554bd1`.
- `VOX_VISUAL_SYSTEM_v1.2.0.zip` — SHA-256 `a2e1fe11a5e78716d7cd1844446cfce3e185afe93371a16c6084fe1271fc5fd2`.
- `VOX_LABORATORY_PACKAGE_v1.1.0.zip` — SHA-256 `c61b592c30d52e321c5f05c6659ea42b3524750d596281382305ec73ebc50779`.
- `VOX PROMPT.pdf` — SHA-256 `38d293996c0ede6ccbd9801adf6f0fdbf5b6bff15bcbc08b428cbc33e929ad4a`.
- `Vox Motion Graphics Skill.zip` — SHA-256 `239e2f1e0778704936ae72377fc2ea46d7f6b4086acc6786bdb3071b08224476`.
- `vox-main estilo 5 e 7.zip` — SHA-256 `c3d5d1f92430d8910fe28f36eb3eb826083b15276d36736c4b711da519ffe5e1`.

### AI GEEK
- `AI_GEEK_PYTHON_REA_MASTER_HANDOFF_2026-11-30.zip` — SHA-256 `84dce03aeeca10b5dff10fb4419d06f3cb832a7b7b14b1cb9c8d5ca5b5329699`.
- `aigeek-documentary-skill.zip` — SHA-256 `2763809fa2f8b4a771abdbb742a70f1919dd50bd846088f40abe8d8ddafcfdd7`.
- `AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip` — SHA-256 `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2`.

## 2. Ownership and implementation traceability

| Reusable mechanism | Current owner(s) | Contract/schema/test evidence | Status and boundary |
|---|---|---|---|
| Episode intake, duration and channel selection | `documentary-orchestrator` | Episode state and A/B/C handoff records | Documented owner. Current default is up to 12 minutes; actual runtime is measured from audio. |
| Five-model selection and episode lock | `documentary-orchestrator`, `visual-model-selector`, one `gd-*` model Skill | Global Dossiers governance v1.1.0; model selector output; episode record | Documented and explicit. Exactly one model is locked for the episode. No per-scene model switching. |
| Optional Style Key (approved reference board + written style rules) | `documentary-orchestrator`, `phase-b-visual-intelligence` | Visual bible/episode planning; no mandatory dedicated field in the active B→C contract | Optional documented practice. It supplements, never replaces, the model manual. |
| Optional through-line object/recurring motif | `documentary-orchestrator`, `phase-b-visual-intelligence` | `CONTINUITY_BIBLE_PROTOCOL.md` and `CONTINUITY_BIBLE_SPEC.md`; object is represented as a recurring continuity entity | Optional. No dedicated `through_line_object_id` field was identified; do not force one into every episode. |
| Topic discovery and candidate shortlist | `documentary-orchestrator`, `phase-a-editorial` | Phase A topic discovery, editorial brief and approval gates | Covered by these two Skills; there is no separate `topic-intelligence` Skill package. No source scoring weights are silently adopted. |
| Research, claims, chronology and editorial evidence | `phase-a-editorial` | Original Phase A v1.1.0 source package, A→B contract, dossier/source register/claim ledger/chronology | Documented and contract-backed. Private YouTube metrics must not be inferred from public views. |
| Real reference-asset discovery, provenance and rights | `asset-research-and-rights` | `ASSET_MANIFEST_SPEC_v1.0.0.md`, JSON schema, source register and asset manifest | Skill and extended schema exist. **Contract gap:** the active Vox B→C v1.1.0 CSV minimum is only `asset_id, scene_id, asset_type, relative_path, approval_status, sha256`; extended rights/provenance/claim/source fields are not automatically consumed by current Preflight/renderer. Preserve them in source payload/sidecars until a versioned contract change. |
| Narration-led visual planning and exact scene coverage | `phase-b-visual-intelligence`, exactly one selected `gd-*` Skill | Scene Plan v2 data dictionary, Visual Planning v2 adapter, Visual Planning QC | Structured and adapter-tested. The adapter preserves advanced fields; preservation does not prove the renderer executes them. |
| Image generation, approval and asset registration | `image-generation` | Image Generation Skill, image/animation governance, approval/hash records | Documented, provider-neutral. No provider runtime or external image-generation job was executed in this audit. |
| Selective I2V after still approval | `generative-video`, `image-generation`, `phase-b-visual-intelligence` | Approved still precondition, provider-neutral `video.generate_from_image` contract, five-second Global Dossiers limit, visual QC | Documented gate. No provider execution was performed. Text-to-Video remains prohibited by current project rules. |
| Layer separation and motion specification | `layer-extraction`, `motion-design` | Layer/asset IDs, initial/final states, fixed/moving elements, depth, easing, camera and timing specification | Documented. Motion must have a narrative reason; HOLD is valid. |
| Deterministic 2D/Remotion composition | `remotion-composition` | B→C package, scene/layer manifests, Remotion capability preconditions, render report | Skill and workflow defined; no homologated real Remotion project/render is claimed. |
| 2.5D and true 3D scenes | `spatial-3d-production`, `motion-design`, `phase-c-execution` | Capability matrix, explicit spatial mode, camera/occlusion requirements and engine registry | Architecture defined; actual Blender/Three.js engine capability on the user's Windows hardware is not homologated. |
| Scene/episode continuity | `phase-b-visual-intelligence`, model Skill, `visual-planning-qc` | Continuity Bible protocol/spec; `continuity_refs` in Scene Plan v2 | Structured continuity register exists. Through-line object is optional, not a mandatory new schema field. |
| Visual plan QC and approval | `visual-planning-qc` | Visual Planning QC checklist, scene plan, source register, approval log and B→C gate | Documented and statically validated; not an executed real-episode review. |
| Measured audio timeline and immutable narration | `phase-a-editorial`, `phase-b-visual-intelligence`, `phase-c-execution`, `render-and-qc` | Vox B→C v1.1.0 timebase, FFprobe measurement, audio SHA-256, synthetic integration test | Measured-duration and hash-preservation path is implemented/tested synthetically. No word-level ASR alignment or real render is established by that test. |
| Engine capability selection and fail-closed routing | `phase-c-execution`, Core capability registry, `remotion-composition`, `spatial-3d-production` | Core capability catalog, adapters, engine capability gates | Architecture/code exists; no production engine has been homologated on the target Windows machine. |
| Technical render, mux and QC | `phase-c-execution`, `render-and-qc` | Render manifest, FFprobe, contact sheets, audio integrity report, QC report | Ownership is clear. No real final MP4 render or audiovisual QC has been completed in this project state. |
| Sound-bed design and audio postproduction | `phase-c-execution`, `render-and-qc` own technical assembly/mux boundaries | AI GEEK source scripts only; no dedicated `audio-postproduction` Skill exists | Not adopted as an automatic process. A separate audio-postproduction Skill/contract would require an explicit future design decision. |
| Persistent episode state, events and artifact hashes | Core service/models/state/event store/workspace; orchestrator | `CORE/README.md`, A/B/C adapters and synthetic integration test | Repository-level persistence/validation exists. Actual Markdown Skill execution by an agent runtime remains untested. |

## 3. Eight Vox prompt workflows — current owners

| Source prompt process | Current owner |
|---|---|
| 1. Narration-led visual planning | `phase-b-visual-intelligence` + selected `gd-*` Skill |
| 2. Approved still → animation prompt | `image-generation` + `generative-video` + `motion-design` |
| 3. Visual audit and correction | `visual-planning-qc` + `visual-revision` |
| 4. Editorial analysis and narrative decisions | `phase-a-editorial` |
| 5. Evidence research for factual scenes | `phase-a-editorial` + `asset-research-and-rights` |
| 6. Evidence → scene composition | `phase-b-visual-intelligence` + Scene Plan v2 + selected model Skill |
| 7. Asset discovery | `asset-research-and-rights` |
| 8. Asset selection, approval and reuse | `asset-research-and-rights` + asset manifest/source register + `visual-planning-qc` |

The source prompt library is therefore mapped to current owner Skills; it is not an independent parallel pipeline.

## 4. What was learned from AI GEEK source code

The original `aigeek-documentary-skill.zip` contains a specific worked example, not a generic multi-model renderer:

- `board_engine.py`: evidence-board renderer with card geometry, tracked paper text, precise underline/circle helpers, red strings/typed tags and continuous camera keyframes. This maps conceptually to `motion-design`, `remotion-composition` and model-specific composition logic, but its code has not been copied into the current Core.
- `vintage_engine.py`: a bespoke 2D silent-film insert with schematic map, car/figures, intertitle, boiling lines, grain/flicker and iris transitions. It is not a universal engine or a sixth visual model.
- `align_timing.py`: a hard-coded example script with an embedded narration string and fixed `D=91.09`; it uses FFmpeg silence detection plus a syllable heuristic to estimate sentence starts. It is not a reusable word-level ASR/timestamp aligner.
- `sound_bed.py`: synthesizes a specific dark drone/pulse/projector/engine bed from a cue JSON; `mix_and_mux.sh` sidechain-ducks and normalizes to -14 LUFS; `splice.sh` replaces frame ranges. These are source examples, not approved universal audio processing. Current narration immutability remains controlling.

The larger AI GEEK master handoff contains the v1.0.2 Production System source, external Preflight v0.2.2, Execution Core v0.1.0 and separate patch/source bundles. Those are distinct packages. Its `FIVE_MODEL_SYNTHETIC_E2E` folder also contains one MP4 and a render report for each of the five Global Dossiers models. The five MP4s were extracted and independently checked: each file's SHA-256 matches its report, and FFprobe confirms 1.0 second, 320×180, 24 fps, H.264 video plus AAC audio. However, every report describes one `composed_still` scene with `camera=STATIC`, `motion=HOLD`, `layer_spec_used=false` and no on-screen text. This is valid smoke evidence that the source renderer can emit a basic MP4 for each model; it is not evidence of model-specific animation, layered composition, a full episode, the current repository renderer or Windows production homologation. The separate package reports are not a recurring current Core CI test. See `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.4.0.md`.

## 5. Test evidence and its exact limit

The current synthetic integration test exercises:
- Phase A A→B adapter;
- Visual Planning v2 adapter;
- Vox B→C exporter;
- B→C ZIP extraction and validation;
- Skill handoff payload validator;
- Core episode/handoff state;
- WAV SHA-256 immutability before/after packaging.

It uses synthetic fixtures. It does **not**:
- execute the Markdown Skills in an LLM runtime;
- call Google Flow, Higgsfield or another provider;
- run the exact external Preflight/Execution Core packages as part of that test;
- execute a Remotion/Blender production render;
- validate a real episode or human audiovisual approval.

CI evidence for code and authoring checks is recorded in `CORE/README.md`; fetch the current branch head before relying on run status.

## 6. Remaining traceability gaps

1. Extended asset provenance/rights fields need a versioned mapping into the active B→C contract before claiming full downstream consumption.
2. Style Key and through-line object are optional documented practices; neither is a mandatory typed field in the active delivery schema.
3. No dedicated audio-postproduction Skill exists; the iGeek sound-bed design is not adopted.
4. No reusable word-level narration aligner is established; do not treat iGeek `align_timing.py` as one.
5. Actual Markdown Skill runtime execution is not covered by the synthetic adapter integration test.
6. No real Remotion/3D engine render or Windows production homologation is established.
7. The source AI GEEK board/vintage engines remain reference implementations; no direct code adoption is approved.

## 7. End-to-end Skill workflow simulation — completed 2026-12-01

The requested manual Skill-by-Skill simulation has been completed and recorded in `DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md`. It applies the owning Skills in sequence (orchestrator → Phase A → Phase B/model/asset/QC → Phase C intake/execution/QC), without Codex or external providers.

Two evidence layers are kept distinct:
- The repository's integrated synthetic test exercises the actual A→B adapter, Visual Planning v2 adapter, Vox exporter, B→C extraction/validation, Skill handoff validator and Core state. It does not execute Markdown Skills in an agent runtime.
- A separate local package, `GD-SYNTHETIC-SKILL-E2E-001`, contains a locally synthesized 4.669977-second narration, two valid programmatic PNGs, two time-anchored scenes, manifests, handoffs and hashes. FFprobe, PNG decoding, hash preservation, scene time bounds and ZIP integrity passed. It was not run through the Core exporter or external Preflight and was not rendered.

Both are synthetic test evidence only. No real editorial research, human approval, rights clearance, external provider operation, final MP4 or production homologation is claimed. The local package stops at `SYNTHETIC_FIXTURE_LOCAL_CHECKS_PASSED_NOT_RENDERED` with `render_ready=false`.


## 8. Re-verification addendum — 2026-12-01

This continuation independently rechecked the following source evidence:

- Recomputed the SHA-256 of VOX_LAB_HANDOFF_EDITABLE_DOCUMENTS.zip and VOX PROMPT.pdf; both match the values in Section 1.
- Extracted the PDF text and confirmed its fixed recipe is 10 beats × 4 seconds = 40 seconds, with a locked-camera instruction. This is a prompt-specific constraint, not a project-wide timing or camera rule.
- Inspected the seven-video contact sheet in the Library. It contains five sampled frames for each named video. The original seven MP4s were not individually accessible in this continuation, so no full-video reinspection or metadata/hash recomputation is claimed.
- Recomputed the SHA-256 of AI_GEEK_PYTHON_REA_MASTER_HANDOFF_2026-11-30.zip; it matches the recorded value. Extracted all five FIVE_MODEL_SYNTHETIC_E2E MP4s, verified each output SHA-256 against its JSON report, and probed each with FFprobe. All five are 1.0 second, 320×180, 24 fps, H.264 video plus AAC audio. Each report describes one composed_still scene, camera=STATIC, motion=HOLD, no layer spec and no on-screen text. This is only a five-model static smoke test, not model-specific animation or full-documentary proof.
- Inspected GD-2026-11-30-AI-WATER-ENERGY in DOCUMENTARY_CHANNELS_SESSION_STATE_2026-11-30.zip. Its manifest is SCRIPT_DRAFT, audio is PENDING_AUDIO, pitch/script approvals are pending, and Phase B is blocked. It is not an approved editorial package and must not be used as if it were.
- The repository's CORE/tests/test_vox_export.py::make_source and CORE/tests/test_pipeline_integration.py::test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow provide a clearly marked synthetic approved fixture. It is suitable for a test-only Skill workflow simulation, not for publication or real episode approval.
