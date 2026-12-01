# DOCUMENTARY_CHANNELS — Handoff to the Next Chat v1.0.0

**Date:** 2026-12-01  
**Repository:** `andrenig-lab/Documentary_Channels`  
**Development branch:** `architecture/portable-agent-skills`  
**PR:** #5 — open, Draft, not merged  
**Purpose:** resume without losing the first conversation's decisions or repeating completed work.

## 1. Absolute source-of-truth rule

The user explicitly instructed that **only the first conversation is authoritative**.

- `Texto colado(2).txt` = complete first conversation, sole historical authority.
- `Texto colado(1).txt` = fragment of the first conversation, not a separate complete chat.
- `Texto colado(3).txt` = second conversation, untrusted work log only. Do not accept its summaries, assistant interpretations, decisions or test claims as authoritative.
- The third chat's assistant interpretations are also not authoritative when they conflict with the first conversation.

The second conversation began with an incorrect reconstruction saying the architecture was still pending, that the Skill-base had to be rebuilt from zero, and that I2V was the exclusive visual method. Those claims conflict with the later approved decisions in the first conversation. The user corrected the starting point in the second conversation, but this does not validate every later implementation claim.

**Rule for this chat:** preserve a later implementation only if it is compatible with the first conversation and its actual code/source/test evidence is verified. Otherwise correct it, mark it unapproved, or remove it. Never reverse the source hierarchy.

Read first:
1. `DECISIONS/PROJECT_DECISION_LEDGER.md`
2. `DOCUMENTATION/PROJECT_RECONCILIATION_AUDIT_2026-12-01.md`
3. This handoff.

## 2. Exact point where the first conversation stopped

The complete first conversation ends at lines 5,442–5,445. The next task is:

**Simulate a complete documentary workflow passing through multiple Skills, from an approved editorial package through visual planning to technical delivery, independently of Codex and external services.**

The last confirmed project focus was **FASE B — Laboratório Vox**. The next task was integration testing, not a new architecture proposal, not a switch to Fern/Python lab work, and not beginning Codex.

Do not restart the project from the beginning. Do not jump straight into engine implementation. Continue from this exact task.

## 3. Decisions that must remain stable

### Architecture
- One integrated user-facing documentary factory, from idea to final reviewed MP4.
- FASE A, FASE B, FASE C and specialist Skills are internal modules of one coordinated workflow.
- A central orchestrator is the single user-facing entry point; separate Skills are allowed internally.
- Preserve the existing Core and verified A/B/C work. The first conversation's later approval to preserve the Core superseded the earlier exploratory "start from zero" instruction.
- Study Fern, Vox and iGeek for processes/mechanisms; do not copy their projects, codebases, provider dependencies or architectures as the system foundation.

### Phases
- **A:** topic discovery, research, evidence, fact-checking, narrative, script, narration, SEO and editorial approval.
- **B:** narration-led visual intelligence, channel/model governance, scenes, assets, composition, motion, continuity, visual QC and handoff.
- **C:** intake, asset preparation, measured timeline, engine selection, composition, animation, render, assembly, mux and technical/audiovisual QC.

### Global Dossiers visual models
Exactly five independent official models:
1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

FLAT VECTOR 2D is a module inside MIXED MEDIA MOTION GRAPHICS, not a sixth model. One model is selected and locked per episode; do not switch models mid-episode.

### Fern
Fern-TV is an editorial/narrative reference only. Fern's own visual identity is not defined or approved. Do not inherit Global Dossiers models or treat the four source-derived Fern families as approved styles.

### Visual generation and animation
- Text-to-Video is not permitted under the approved workflow.
- Image-to-Video is optional, only from a user-approved base still, and limited to five seconds per generative segment.
- I2V is not mandatory for every scene or model.
- Procedural animation, code-driven 2D, 2.5D, true 3D and selective generative video are valid methods when supported by the approved visual plan and verified engines.
- Google Flow is a replaceable provider, not the architecture's foundation.
- Python, FFmpeg, Remotion, Blender/Three.js and other engines are selected by the required result and verified capabilities.

### Audio
Approved narration/audio is immutable. Never cut, accelerate, stretch, shorten, reorder or replace it to fit visuals. Measure real audio and adapt visuals to it.

### Codex
Codex is the later implementation/operator stage. Finish the architecture, knowledge, Skills, contracts and independent integration checks first. Do not start Codex now.

## 4. Current repository checkpoint

At the latest inspected checkpoint:
- Last CI-tested Core code head: `319636c3d099e1767e6795837b37ed03621a6f3a` (Core Tests #658, 106/106 Windows and 106/106 Ubuntu). Last CI-tested Skills head: `cad6c54589baf34c20d23783e50a46f9a4b7a982` (Agent Skills Validation #496). The branch has since advanced through documentation/policy commits; fetch the live branch ref before starting work. The latest code/authority commit from the earlier reconciliation remains `c1651fe13c1ee5af0f38e59957e7ed4fe32ce654`.
- PR #5 remains open, Draft and unmerged.
- PR #5 is open, Draft and unmerged.
- `main` is behind the development branch; do not merge without explicit user authorization.
- Development branch: `architecture/portable-agent-skills`.
- The repository contains the Core, 22 Skills (one orchestrator plus 21 specialist Skills), five Global Dossiers manuals, the Flat Vector module, Phase A/B/C documentation, Vox/iGeek reference findings, Fern reference playbook, schemas, adapters, exporters and tests.

Recent reconciliation commits in this chat:
- `d7b98c3f0a44163e1758176ec833757e9ebaccdc` — Decision Ledger rewritten so the first conversation is the only authority.
- `defac265e44ee05dc03a92c4a44ad2fc3ead5618` — repository reconciliation audit rewritten against the first conversation only.
- `dc569990e160c88cd9357403f44d9345dd4a4041` — v1.3 FASE C report marked superseded with correction notice.
- `60b59d8b9c67ebbbdaf843c3fbfd998a2bab161f` — new FASE C source/patch compatibility correction v1.4.0.
- `d83351ba4cfab9b960bc9c254e6cde99525d6f40` — added an integrated synthetic test spanning A→B adapter, Visual Planning v2, Vox exporter, B→C importer, Skill handoff validator and Core state.
- `5fb7f728a54f9c072c227bb7c1ba2454f8ddd321` — Phase C Skill updated with the verified source/patch chain.
- `871c7528b6d6ee692bfb63bb9265629935e95395` — README updated with source-authority and handoff links.
- `f089501ed18db0eca678a06c0ff6314c2c91184e` — root `AGENTS.md` updated to enforce first-conversation authority; Core and Skills CI passed on this exact head.
- `c1651fe13c1ee5af0f38e59957e7ed4fe32ce654` — central orchestrator now reads the Decision Ledger and current cross-chat handoff before routing; Core and Skills CI passed on this exact head.
- `618bc971a0454673d6feea6c025bb9a846688215` and `11c43128c682ec0fdbda8621cd2a3f7f131146c5` — documentation-only updates to audit and handoff.

The integrated synthetic test was added after the earlier partial test was found not to call the Visual Planning adapter or Vox exporter. On Core code head `319636c3d099e1767e6795837b37ed03621a6f3a`, Core Tests run **#658 / 46626345243** passed: **106/106 on Windows and 106/106 on Ubuntu**, Python 3.12. It covers the integrated A→B adapter, Visual Planning v2 adapter, Vox exporter, B→C intake, rights gate, handoff validator and Core state. Agent Skills Validation run **#496 / 46626224616** passed on Skills head `cad6c54589baf34c20d23783e50a46f9a4b7a982`: 22 packages, zero authoring gaps, **63 references, zero missing**, structured visual-spec tests passed on Windows and Ubuntu, and Phase B homologation audit passed. These tests do not execute Markdown Skills in an agent runtime or run the exact external source ZIPs as part of CI.

## 5. Important FASE C source correction

Do not repeat the inaccurate claim that the pristine Execution Core v0.1.0 already contains the Visual Intent Bridge.

Pristine `FASE_C_EXECUTION_CORE_v0.1.0.zip`:
- SHA-256: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.
- Has native `visual_specs_dir` loading, per-scene spec paths, layers and keyframes.
- Does **not** have a first-class `visual_intent` object or structured `text_overlays` array.

The separate `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` package is not the same archive. Its pristine Visual Interpreter also lacks `visual_intent` and `text_overlays`, though its renderer has limited layer and onscreen-text support.

Patch sequence:
1. `apply_visual_intent_bridge.py` adds the separate semantic `visual_intent` bridge.
2. `apply_structured_visual_specs_bridge.py` v1.4 requires v1.3 markers and refuses pristine/unpatched or partial states.
3. Neither patch is verified as installed on the user's Windows machine.

Use `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.4.0.md` as the corrected source. v1.3.0 is marked superseded. Never install patches on the user's Windows system in this chat; target installation is a later Codex/Windows homologation task.

The reported synthetic endpoint is `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`. No real render or final QC is proven.

## 6. Work that is still incomplete

1. The repository-level adapter/exporter/handoff integration test is implemented and passed in Core Tests. It is synthetic and does not execute Markdown Skills in an LLM runtime. A separate manual Skill-by-Skill simulation and local media/package fixture have now been completed and recorded in `DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md`; those are still synthetic and do not constitute a real episode or agent-runtime execution.
2. The exact Preflight v0.2.2, Execution Core v0.1.0 and structured B→C synthetic delivery ZIPs are present in the active working session; their SHA-256 values match the runbook. Preflight tests passed 6/6. In an isolated copy, the v1.3/v1.4 bridge transformations were locally reproduced, and Execution Core tests passed 54/54. The structured-sidecar package then reached `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` with `render_ready=false` using a no-command synthetic capability declaration; text overlays, structured sidecars, layers and keyframes were preserved for both scenes. This is not yet the exact combined probe: `CORE/scripts/verify_vox_export_against_fase_c.py` still needs to run because it invokes the project-owned Vox B→C validator and asserts the `TEST_ONLY` rights boundary. The fixture is not legally cleared, the importer still reports the nested Visual Handoff Index as missing, and no render/QC or Windows homologation is proven. The source ZIPs remain outside Git. See `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md`, section 9.
3. **Completed in this continuation:** restored all seven missing top-level Phase A source documents verbatim from `DOCUMENTARY_CHANNELS_FASE_A_v1.1.0.zip`. The repository now mirrors 10/10 top-level source documents, 13/13 templates and the general A/B/C contract. All ten GitHub source-document contents were independently SHA-256 checked against the original ZIP and match exactly. This check caught three older source mirrors that had previously been labeled verbatim but did not match; they were corrected and re-verified. See `PHASE_A/SOURCE_PACKAGE_MANIFEST_v1.1.0.md` for exact source hashes and paths.
4. **Completed in this continuation:** recovered the original 123,402,188-byte `DOCUMENTARY_CHANNELS.zip` from the Library, reverified archive SHA-256 `daf56b3338a3137174d9a1418a313e0ef9c9265d73a4930821e14bebb011a4d2`, extracted the complete 218-file DOCUMENTARY_INTELLIGENCE subtree into an isolated verification directory, and generated a per-file SHA-256 inventory (218 rows, 4,794,783 bytes; 140 TXT, 70 CSV, 8 GZ). The inventory is in the Library at `/DOCUMENTARY_CHANNELS/DOCUMENTARY_INTELLIGENCE_SOURCE_FILE_INVENTORY_v1.0.0.csv`, SHA-256 `c8825577aa180b203bd8a240c3beb19bc4b04a2cf4abd25e21c06a53242add2b`. It includes all eight FERN_001–008 `.info.json.gz` sidecars missing from the earlier 210-file extraction. The original source base remains unchanged and the 218 files are not mirrored into GitHub; see `DOCUMENTARY_INTELLIGENCE/SOURCE_ARCHIVE_MANIFEST_v1.0.0.md` and the completed `DOCUMENTARY_INTELLIGENCE/CONTENT_AUDIT_v1.0.0.md`.
5. **Completed in this continuation:** performed a source-grounded content audit of DOCUMENTARY_INTELLIGENCE, including phase findings, evidence limits, source taxonomy discrepancies and the absent `06_*` directory reference. See `DOCUMENTARY_INTELLIGENCE/CONTENT_AUDIT_v1.0.0.md`.
6. **Completed in this continuation:** compared the five current Global Dossiers manuals against canonical governance, original prompt packages and five-point samples from all seven reference MP4s. See `VISUAL_MODELS/GLOBAL_DOSSIERS/REFERENCE_COMPARATIVE_AUDIT_v1.0.0.md` and `RESEARCH/REFERENCE_STUDIES/VOX_VIDEO_REFERENCE_INVENTORY_v1.1.0.md`. The audit is sample-level, not a full audiovisual analysis; no manual rewrite was justified.
7. **Completed in this continuation:** traced the Vox/iGeek mechanisms to owning Skills, schemas, contracts, adapters and tests. See `RESEARCH/REFERENCE_STUDIES/VOX_IGEEK_MECHANISM_TRACEABILITY_v1.0.0.md`. The report records the extended asset-manifest contract gap, optional Style Key/through-line fields, missing audio-postproduction Skill and unverified runtime/render limits.
8. **Completed in this continuation:** performed the requested manual multi-Skill workflow simulation and built a separate local synthetic package with valid PNGs, locally synthesized narration, scene timestamps, handoffs, hashes and local media/ZIP checks. It stops before Core exporter execution and rendering; see `DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md`.
9. **Completed in this continuation:** independently ran the exact Preflight v0.2.2 and Execution Core v0.1.0 source packages against a v1.1.0 synthetic Vox delivery. Added exporter-version compatibility, persistent-workspace probe, Windows wrapper/runbook and a project-owned B→C rights gate. The v1.5 probe's specific synthetic ZIP lacked a Visual Handoff Index and per-scene visual specs, so the external runtime reported `VISUAL_SPEC_MISSING`; that result remains valid for that ZIP only.
10. **Completed repository components after that probe:** implemented the Visual Handoff Index, structured Phase B sidecar validator/schema v1.0.1, native per-scene runtime adapter, exporter orchestration candidate and exact-source probe harness. The exporter preserves legacy B→C v1.1.0 compatibility without structured opt-in. Core Tests run #790 / 46635907572 passed **153/153 Windows and 153/153 Ubuntu**. Agent Skills Validation run #580 / 46635907566 passed all three jobs. The generated CI artifact `vox-bc-export-structured-sidecar.zip` has 35 entries, two approved scene specs, a COMPLETE Visual Handoff Index, verified mapping/index/spec/audio hashes, and no rendered video. Inner ZIP SHA-256: `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`.
11. **Current next technical task:** run the updated exact-source probe with `/mnt/data/vox-bc-export-structured-sidecar.zip` and the exact Execution Core v0.1.0 source ZIP (SHA-256 `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`). The probe validates mapping/hash/provenance/timing, applies the v1.3/v1.4 bridges only to the extracted source copy, runs that source's TESTS suite, and passes the mapping/specs directory into both runtime passes. Use `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md` for the exact probe procedure. The exact Preflight v0.2.2 and Execution Core v0.1.0 source ZIPs are present in `/mnt/data/source_probe_inputs/` and their pinned SHA-256 values were reverified. The exact combined harness was reviewed but could not be executed because the active local workspace does not contain an executable checkout of the repository's `CORE/` and `PHASE_C_EXECUTION/PATCHES/` tree. Keep `render_ready=false`; no renderer or production MP4 is part of this probe. Run the PowerShell wrapper on the target Windows machine only when the user authorizes that local test.
11. Confirm the latest Core Tests and Agent Skills Validation runs, update all current-head CI references, then prepare the final Codex handoff. Do not start Codex before the user asks to transition.

## 7. What not to do

- Do not use the second conversation as decision authority.
- Do not restart architecture from zero or delete the Core wholesale.
- Do not treat 22 Markdown Skills as proof that an agent has discovered or executed them.
- Do not describe the current partial tests as a complete real production pipeline.
- Do not claim a render from `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`.
- Do not claim target Windows/GPU, Google Flow, Remotion, Blender, animation, mux or audiovisual QC is homologated.
- Do not define Fern's visual identity.
- Do not merge PR #5.
- Do not change approved narration to fit visuals.

## 8. First action for the next chat

1. Read the Decision Ledger and this handoff.
2. Fetch the live branch head and PR #5 metadata; do not rely on a stale commit SHA in this document.
3. Preserve the passing Core/Skills CI evidence unless code changes invalidate it.
4. Review `DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md` and the attached synthetic ZIP. Do not repeat the simulation unless a concrete defect is found; do not mistake it for a real episode or production render.
5. Run the exact-source probe with the verified structured-sidecar artifact and the exact Execution Core v0.1.0 source ZIP. The exact Preflight v0.2.2 ZIP is already present at `/mnt/data/source_probe_inputs/AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip`; do not ask the user to reattach it. Core Tests #774 and Agent Skills Validation #569 are green. Keep the PowerShell wrapper as an optional target-Windows test requiring the user's authorization.
6. Update this handoff with exact commits, current CI evidence and the next remaining task after each substantial milestone.

The next chat must not ask the user to repeat already documented decisions or re-perform completed source inspection. If a source file or package is needed, inspect the exact repository/library artifact before making a claim.


---

## 2026-12-01 — Cross-stage audit and Stage 4 correction

Read `DOCUMENTATION/AUDIT_STAGES_1_TO_4_2026-12-01.md` before further implementation. It supersedes older continuation notes where their Stage 4 status differs.

- The approved architecture still has three phases A/B/C. The numbered Stages 1–4 are workstream groupings, not additional production phases.
- Stages 1–3 are aligned at repository/specification and synthetic-integration level. They do not prove agent-runtime or real production behavior.
- Stage 4's asset acquisition/intake chain passed one live still-image test: three providers searched, one image downloaded, metadata-inspected, inventoried and registered in Core; SHA-256 matched.
- Important correction: the live run did **not** perform multimodal semantic image interpretation. Human rights/attribution approval and claim/scene validation against a real approved episode also remain pending. Do not report Stage 4 as fully production-homologated.
- The one-time runner `ASSET_INTELLIGENCE/live_homologation.py` and workflow `.github/workflows/asset-intelligence-live.yml` were removed after the successful run. Keep run #3 as historical evidence; do not recreate a permanent live-provider CI job.
- Corrected Stage 4 report: `ASSET_INTELLIGENCE/STAGE_4_COMPLETION_REPORT.md`.
- Core Tests #832 passed on Ubuntu and Windows; Agent Skills Validation #608 passed all jobs. The later commits only remove the one-off harness and update documentation/reporting.
- PR #5 remains open, Draft and unmerged. Do not merge.
- Do not start Codex or production rendering until the user explicitly authorizes the transition.

The next action is to decide/complete the remaining Stage 4 semantic-review and real-episode gates, or explicitly define the next execution milestone under A/B/C. Do not invent a new FASE D or assume that a numbered Stage 5 is already a canonical project phase.


### Stage 4 sample image review — audit addendum

- After the live technical run, the original Wikimedia image URL used by the run was visually inspected in the audit. The visible content is a lunar module on the lunar surface and an astronaut in a spacesuit in the foreground.
- This is a basic manual description of the source image only. It is not bound to the downloaded file's SHA-256, does not establish the exact mission/date, and does not validate relevance to any episode claim.
- Therefore semantic inspection is no longer wholly untested, but hash-bound approval, rights/attribution review and real episode claim/scene validation remain open.
- See the corrected `ASSET_INTELLIGENCE/STAGE_4_COMPLETION_REPORT.md` and `DOCUMENTATION/AUDIT_STAGES_1_TO_4_2026-12-01.md`.


## 2026-12-01 — Exact-source harness review update

- Verified the active workspace contains all three pinned inputs: Preflight v0.2.2, Execution Core v0.1.0 and the structured-sidecar B→C delivery. Their SHA-256 values match the runbook.
- Reviewed the exact repository harness `CORE/scripts/verify_vox_export_against_fase_c.py`, the project-owned Vox B→C validator and both official bridge patchers. The official harness applies those patchers to an extracted copy, runs the patched Core TESTS suite, invokes the project validator, and asserts that the synthetic fixture remains rights-not-cleared. It deliberately uses a no-command capability adapter and stops before rendering.
- The official combined harness was **not executed**: the active local workspace has the ZIP inputs and isolated extracted packages, but not an executable checkout of the repository's `CORE/` and `PHASE_C_EXECUTION/PATCHES/` tree. The previous 54/54 tests came from locally reproduced bridge logic, not the official patcher scripts. Do not conflate these results.
- A static integrity audit of the structured-sidecar ZIP passed all ten checks for manifest/audio/index/mapping/spec hashes, scene identity/count consistency and both approved scene specs.
- Confirmed the external Core v0.1.0 importer hardcodes a root-level `VISUAL_HANDOFF_INDEX.json` and expects a legacy `artifacts` schema. The actual structured index is nested at `vox_source/plans/VISUAL_HANDOFF_INDEX.json` and uses a `scenes` schema. The warning is therefore expected and non-blocking when the v1.4 mapping/spec paths are explicitly supplied. Do not patch by changing only the path; schema compatibility must be designed explicitly.
- The fixture is synthetic and uses `license_status=TEST_ONLY`; the project-owned rights gate must remain false. External Asset Registry eligibility is not rights clearance. No renderer, animation, mux, audiovisual QC or Windows/GPU homologation has occurred.
- Updated runbook: `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md`, section 10. Commit: `73683aecd995b7093c41b8522536fc0c756cc70d`.


## 2026-12-01 — Renderer compatibility checkpoint

A separate technical audit was completed against the existing `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` Pillow + FFmpeg renderer baseline. This package is not the same as the external `FASE_C_EXECUTION_CORE_v0.1.0.zip`.

Evidence:
- The renderer baseline package's isolated unit suite passed **49/49**.
- The current synthetic Execution Core capability union was evaluated against `aigeek_ffmpeg`, basic FFmpeg and the Remotion candidate profile. No adapter was compatible. The fixture contains a synthetic composition label and explicitly requires layer-keyframe capability; do not generalize this result to a real episode or inflate adapter capability claims.
- The renderer expects normalized delivery + timeline + Asset Registry + optional Visual Execution Plan; it does not directly consume the new Core's `composition_manifest.json`.
- The existing renderer's layer path does not interpret the new sidecar's nested `transform` and per-layer keyframe schema. Its current text path does not implement the full `text_overlays[]` placement/style/overflow contract. It has a limited approved-video animation path, camera filters, cuts/fades and audio-preserving assembly.
- No render was run. The structured fixture is `TEST_ONLY`; rights clearance remains false.

New report: `CORE/FASE_C_RENDERER_COMPATIBILITY_GAP_AUDIT_v1.0.0.md`. Runbook updated in section 11.

**Next technical milestone:** design and test a fail-closed adapter from the new Execution Core outputs to the existing Pillow + FFmpeg renderer, preserving transforms, exact text overlays, timing, approved-video animation and immutable narration. Keep the official exact-source harness as a separate pending gate until a reproducible repository checkout is available. Do not render the synthetic fixture or claim production homologation.


## 2026-12-01 — FASE C renderer adapter milestone

The current FASE C reconciliation is `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.7.0.md`; v1.6.0 is explicitly superseded. This corrects the stale statement that the Preflight ZIP was missing: all three exact source ZIP inputs are present and their hashes match the pinned values.

Additional verified work:
- The exact official combined source-probe harness, project-owned Vox B→C validator and both official patchers were source-reviewed. The harness itself has **not** run because the active local runtime has no executable repository checkout; direct Git clone could not resolve GitHub. Do not claim exact combined validation passed.
- The structured package's ten static integrity checks passed.
- The separate existing `DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2` Pillow + FFmpeg renderer baseline was extracted from the master handoff archive; its isolated test suite passed **49/49**.
- The baseline renderer does not directly consume the new Execution Core Composition Manifest, does not map nested structured layer transforms/per-layer keyframes, and does not implement the full positioned `text_overlays[]` contract.
- A capability check against the current synthetic fixture selected no real adapter. This fixture includes a synthetic composition label and explicit layer-keyframe requirements; do not generalize this result to a real episode or inflate profile capabilities.
- No render was run. The fixture remains `TEST_ONLY` and the project-owned rights gate remains false.

New documents:
- `CORE/FASE_C_RENDERER_COMPATIBILITY_GAP_AUDIT_v1.0.0.md` — source-level renderer compatibility findings and 49/49 unit-test evidence.
- `CORE/FASE_C_RENDERER_ADAPTER_CONTRACT_v0.1.0.md` — proposed fail-closed adapter contract; not implemented/approved.
- `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.7.0.md` — current consolidated status.
- `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md` sections 10–11 — exact-source and renderer checkpoints.

**Next technical task:** implement and test the proposed adapter in an isolated branch/module, after the official exact-source harness can run from a reproducible repository checkout. Keep B→C v1.1.0 unchanged, keep the structured sidecar optional, do not render the synthetic fixture, do not install anything on the user's Windows system, do not start Codex, and do not merge PR #5.


## 2026-12-01 — Renderer Bridge v0.1.0 candidate

The initial fail-closed renderer bridge is implemented in the repository branch:
- `CORE/documentary_core/adapters/renderer_bridge_v0_1.py`
- `CORE/tests/test_renderer_bridge_v0_1.py`
- exports added to `CORE/documentary_core/adapters/__init__.py`
- implementation boundary: `CORE/FASE_C_RENDERER_BRIDGE_IMPLEMENTATION_v0.1.0.md`
- Phase B/renderer contract audit: `CORE/FASE_C_RENDERER_SCHEMA_COMPATIBILITY_AUDIT_v1.0.0.md`

The bridge consumes the Composition Manifest, timeline and Asset Registry. Its public entrypoint accepts a delivery root and calls the project-owned `validate_delivery` internally with synthetic-fixture acceptance disabled; the private mapper receives the resulting `VoxDelivery` object. It checks delivery identity/rights, synthetic classification, model lock, asset hash-bound approval/rights, asset links, timing correspondence and measured chapter-audio coverage.

It maps only explicit legacy `x/y/width/height` layer records with fit policy. It accepts only full-frame NORMALIZED 2D with static 2D orthographic identity camera, HOLD/static motion and CUT/NONE transitions. It blocks nested structured transforms/anchors, ambiguous geometry, missing fit policy, time-varying keyframes, positioned `text_overlays[]`, non-opaque alpha, masks, depth, video layers, unsupported constraints, moving camera families, 2.5D/3D, perspective, world/pixel coordinate spaces and unsupported transitions. It never sets `render_ready=true` and never invokes the renderer.

The Phase B v1.0.1 schema has normalized `bounds`, but does not fully define the operational `position`/`anchor` pivot relationship and has no fit field. The legacy renderer's default fit cannot be silently assumed because the Phase B contract prohibits defaults. See the schema compatibility audit.

Repository bridge suite: **19 tests**. Core CI passed on Windows and Ubuntu at commit `6e0e93ba94a4f75e7660d0bbb78f1b2bd0798858` (run `46666018109`), including unit tests, Asset Intelligence tests, synthetic artifact upload, wheel build and adapter packaging verification. Agent Skills Validation passed (run `46666017786`). The synthetic Core fixture remains **BLOCKED**; no render was run.

**Next technical task:** resolve the Phase B transform/pivot and fit-policy contract before attempting structured transform mapping. Then implement text overlays as a real renderer feature with style resolution and no-truncation tests. Keep unsupported features blocked. In parallel, obtain a reproducible checkout and run the official exact-source harness. Do not render the synthetic fixture or merge PR #5.


## DIREÇÃO ATUAL — 2026-12-01 (SUPERA AS PRÓXIMAS ETAPAS ANTERIORES)

**Correção de escopo para evitar trabalho duplicado:** a cópia atual de `DOCUMENTARY_CHANNELS.zip` contém `FASE_C_EXECUCAO_TECNICA/PRODUCTION_SYSTEM`, o runtime integrado ativo da FASE C. Seu `CORE/render_engine.py`, `engine_adapters.py` e `composition_engine.py` têm os mesmos SHA-256 do baseline já auditado anteriormente:
- render_engine.py: `5e2024a0573a2ff5440e2509d6421fe3f07c3480d1f90cd46466e7dca4b36bb5`
- engine_adapters.py: `88d6c6b9a66b497bc804e4c6d5f4ba07ca6240d59127cd48c246db2aee6bedeb`
- composition_engine.py: `b66fb8f4613f68a8917100b81931a8fb550704c7bef22440b30af08e93e2261e`

Esse runtime já cobre o caminho de produção limitado e documentado: cinco modelos Global Dossiers; composição explícita de imagens e primitivas 2D; texto exato por camada e campo legado; vídeos de animação aprovados, inclusive overlay alpha; limite de cinco segundos para animação generativa; movimentos conservadores de câmera; cortes/fades; montagem de capítulos, mux e QC técnico. Os limites (sem keyframes vetoriais arbitrários, sem 3D/parallax verdadeiro, sem transições especiais não implementadas e sem geração I2V dentro da FASE C) já estão declarados em `PHASE_C/ACTIVE_PRODUCTION_SYSTEM_CAPABILITY_BASELINE_v1.0.2.md` e `PRODUCTION_SYSTEM/DOCS/FASE_C_CAPABILITY_MATRIX_v1.2.0.md`.

O pacote registra 49/49 testes unitários aprovados e smoke sintético dos cinco modelos com MP4 e `RENDERED_QC_PASSED`. A auditoria Stage 3 registra também a passagem da fixture sintética pelo fluxo integrado até `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`. Isso demonstra componentes e integração sintética; não homologa episódio real nem Windows do usuário.

**Decisão operacional para concluir sem ampliar escopo:**
1. Manter Vox B→C v1.1.0 como contrato ativo. O sidecar estruturado v1.0.1 continua opcional.
2. Não desenvolver outro renderer, não introduzir Remotion/Blender/Manim e não reescrever o Production System.
3. O Renderer Bridge v0.1.0 no Core central fica como adaptador opcional entre o novo Composition Manifest e a entrada `visual_plan_path` do Production System. Não é pré-requisito para o fluxo B→C v1.1.0 legado nem motivo para alterar agora o schema da FASE B.
4. Não gastar mais ciclos resolvendo `anchor`/`fit` para o sidecar enquanto nenhum episódio aprovado depender desse caminho. A política de contain/pad já consta no capability matrix do Production System para stills do fluxo atual.
5. A única homologação funcional que falta é receber **um pacote B→C real, atual e aprovado** do Laboratório Vox, executar uma vez no ambiente Windows de produção, conferir MP4/relatório, integridade do áudio e inspeção visual de frames. Não reutilizar fixtures sintéticas como substituto.

**Próxima ação do agente:** preparar e conferir somente o comando/runner e os pré-requisitos para a primeira entrega real; quando o ZIP real estiver disponível, executar o fluxo completo uma vez e corrigir apenas falhas observadas. Não repetir auditorias já concluídas, não criar novos relatórios intermediários, não disparar CI por alterações apenas documentais e não alterar PR #5/merge sem autorização.

Este direcionamento substitui as notas anteriores que colocavam a resolução de `anchor`/`fit`, a implementação de um novo renderer ou o harness exato como pré-requisitos para concluir o fluxo de produção ativo.
