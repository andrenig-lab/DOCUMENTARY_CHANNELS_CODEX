# End-to-End Skill Workflow Simulation — v1.0.0

**Date:** 2026-12-01  
**Purpose:** simulate one complete DOCUMENTARY_CHANNELS episode workflow across its owning Skills, from an approved A→B envelope through Phase B planning and Phase C technical intake, without Codex or external providers.  
**Classification:** SYNTHETIC TEST ONLY — NOT A REAL EPISODE, NOT PUBLICATION-READY, NOT A REAL USER APPROVAL.

## 1. Why this is a synthetic fixture

The available episode package GD-2026-11-30-AI-WATER-ENERGY is not eligible: its manifest is SCRIPT_DRAFT, its audio is PENDING_AUDIO, pitch/script approvals are pending, and Phase B is explicitly blocked. It must not be represented as an approved editorial package.

The simulation therefore uses the repository's own explicit synthetic fixture:
- Source builder: CORE/tests/test_vox_export.py — VoxExportTests.make_source
- Integrated flow: CORE/tests/test_pipeline_integration.py — test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow
- Episode: SYNTHETIC_EPISODE
- Channel: GLOBAL_DOSSIERS_TEST_CHANNEL
- Visual model: MIXED_MEDIA_MOTION_GRAPHICS
- Internal module: FLAT_VECTOR_2D
- Chapter: CH001, 4.0 seconds
- Scenes: SC001 (0–2s) and SC002 (2–4s)
- Narration anchors: SEG001 and SEG002
- Asset: AS001, shared across both scenes
- Source/provenance: SYNTHETIC_TEST_FIXTURE
- Approval actor: TEST_FIXTURE only

The fixture's APPROVED_FOR_PHASE_B and APPROVED_FOR_PHASE_C states are test flags, not user approval. The image file contains synthetic test bytes rather than a decodable production image. The audio is a valid four-second silent WAV used to test packaging/hash behavior, not narration. The source register deliberately says TEST_ONLY and NOT_PRODUCTION_EVIDENCE.

## 2. Skill-by-Skill execution trace

| Order | Skill / owner | Input consumed | Decision applied | Output / state |
|---:|---|---|---|---|
| 1 | documentary-orchestrator | Project authority, decision ledger, synthetic episode request | Route one Global Dossiers test episode through A → B → C; do not use the ineligible AI Water Energy draft | Episode state SYNTHETIC_TEST_ONLY; one model lock required |
| 2 | phase-a-editorial | Synthetic thesis, two narration segments, synthetic claim/source records, 4s WAV/hash | Preserve exact script/audio references; do not invent real evidence or present the fixture as factual documentary research | A→B envelope marked APPROVED_FOR_PHASE_B_TEST_ONLY |
| 3 | visual-model-selector | Global Dossiers channel + test fixture | Lock MIXED_MEDIA_MOTION_GRAPHICS once; FLAT_VECTOR_2D is an internal module, not a sixth model | Model lock recorded; no scene-level model changes |
| 4 | phase-b-visual-intelligence | Approved-for-test A→B envelope, complete synthetic narration, measured fixture duration, scene anchors | Two semantic scenes, 0–2s and 2–4s; retain exact narration anchors and chapter-local timebase | Scene Plan v2 with SC001/SC002 and SEG001/SEG002 |
| 5 | gd-mixed-media-motion-graphics | Locked model + FLAT_VECTOR_2D module | Keep one explanatory graphic grammar; use synthetic illustration only; do not treat test graphic as evidence | Model-compliance intent recorded |
| 6 | asset-research-and-rights | AS001 and synthetic source register | Classify source/provenance as SYNTHETIC_TEST_FIXTURE; rights status TEST_ONLY; no claim of real archival provenance or publication clearance | Asset/source records preserved; production clearance BLOCKED |
| 7 | image-generation | Test asset bytes and scene IDs | No Google Flow, Nano Banana or external provider call; use fixture bytes only to test path/hash/reference behavior | AS001 path/hash recorded; no real image-generation result |
| 8 | motion-design | Scene Plan v2 + animation_plan.csv | Scene Plan v2 marks both scenes HOLD. The separate animation-plan row contains a synthetic “reveal network lines” action but remains PENDING_REVIEW and is not executable. No I2V is selected. | HOLD retained; pending animation record preserved but not promoted |
| 9 | visual-planning-qc | Scene plan, asset/source/approval records, transcript anchors and model lock | Structural fixture checks can pass; real production QC cannot pass because the image is not decodable, source is synthetic, rights are TEST_ONLY and approvals are not human approvals | READY_FOR_SYNTHETIC_TEST_HANDOFF only; NOT_READY_FOR_PRODUCTION |
| 10 | Skill handoff validator / Core state | A→B and B→C structured handoff envelopes, artifact paths, hashes and approval states | Validate required fields and preserve source payload/state; do not manufacture real approval | Synthetic A→B and B→C handoffs accepted by repository tests |
| 11 | phase-c-execution | Synthetic B→C delivery ZIP, model lock, WAV/image hashes and chapter-local timing | Run repository exporter, extract ZIP, validate structure/IDs/scene references/hash fields; no engine is selected for rendering | Export status SYNTHETIC_TEST_PACKAGE_VALIDATED; composition plan validated, not rendered |
| 12 | render-and-qc | Validated synthetic delivery package | Do not claim render success when no renderer ran; retain the explicit non-rendered state | NOT_RENDERED; no final MP4; no audiovisual approval |

## 3. Contract and adapter path actually covered by the repository test

The integrated test exercises the following repository components in sequence:
1. Phase A A→B adapter via adapt_editorial_handoff_v1_1.
2. Core channel/episode state creation and A→B handoff recording.
3. Skill handoff validation for the synthetic A→B transfer.
4. Actual Visual Planning v2 adapter via adapt_scene_plan_v2_rows, preserving two scene rows and their narration references.
5. Actual Vox B→C exporter via export_phase_b_to_vox_delivery.
6. Delivery ZIP extraction and B→C validation via extract_delivery_zip and validate_delivery.
7. Synthetic B→C Skill handoff validation and Core handoff-state recording.
8. SHA-256 equality for the source WAV and the WAV inside the extracted delivery.

The test explicitly states that it is not an agent-runtime, external-provider, exact external Preflight, renderer or real-episode test. Its post-extraction validate_delivery call uses probe_audio=False; therefore this test must not be described as a complete post-extraction FFprobe/media probe.

## 4. Negative controls present in the test suite

The integration suite also contains rejection tests for:
- unapproved assets;
- audio mutation after approval;
- missing Phase approvals;
- visual-model changes inside one episode;
- narration/transcript text mismatch;
- unsafe ZIP path traversal;
- Fern attempting to inherit Global Dossiers model governance.

These tests are valuable because they verify fail-closed behavior, not merely the happy path.

## 5. What this simulation proves

**Proved by repository test evidence:**
- A synthetic approved-for-test A→B envelope can be adapted and preserved.
- The Visual Planning v2 adapter can map two scenes and preserve narration references.
- The Vox exporter can package the synthetic source into a B→C v1.1.0 candidate delivery.
- The package can be extracted and structurally validated.
- Structured Skill handoffs and Core state can be recorded.
- The WAV bytes/hash remain unchanged across the tested package path.
- Negative cases are represented in the integration test suite.

**Not proved:**
- Markdown Skills were invoked by Codex, Claude Code, Antigravity or another agent runtime. This was a manual Skill-by-Skill desk simulation plus repository adapter-test evidence.
- Phase A research or fact-checking was performed. The fixture contains no real documentary evidence.
- The synthetic image is a valid visual asset or passes image inspection.
- A real human approved the image, animation or editorial package.
- Google Flow or any external provider was called.
- I2V, procedural animation, Remotion, Blender or Three.js executed.
- The exact external Preflight v0.2.2 / Execution Core v0.1.0 was run by this integrated test.
- A final MP4 was rendered or audiovisual QC completed.
- Target Windows/GPU production was homologated.

## 6. Final state and next gate

**Workflow result:** A→B → Visual Planning v2 → B→C exporter → extraction/validation → Skill handoff/Core state completed for the synthetic test fixture.

**Terminal production state:** COMPOSITION_PLAN_VALIDATED_NOT_RENDERED / NOT_RENDERED.

The simulation correctly stops before renderer execution. Do not promote this fixture to a real episode, production approval or final MP4.

Next technical gate: make the separate source-level Preflight v0.2.2 / Execution Core v0.1.0 compatibility probe reproducible without committing user-owned source packages. After that, review the remaining source/contract gaps and prepare the Codex transition only when explicitly authorized.


## 7. Independent local media/package simulation

In addition to the repository's adapter-level test, a separate local test-only package was built and checked without Codex or external providers:

- Episode: GD-SYNTHETIC-SKILL-E2E-001
- Locked model: MIXED_MEDIA_MOTION_GRAPHICS
- Internal module: FLAT_VECTOR_2D
- Audio: local espeak-generated spoken test narration; FFprobe measured 4.669977 seconds, PCM s16le, 22,050 Hz, mono
- Audio SHA-256 before packaging: 8189026cdf0d535da93490abc9826cd5dcf41e572f9d6a092749f30cf7e3ac97
- Audio SHA-256 after copying into the delivery tree: identical
- Scene coverage: SC001 0.000000–2.158186s; SC002 2.158186–4.669977s. Transcript anchors SEG001 and SEG002 preserve the exact two spoken sentences; the 0.22s inter-sentence pause remains covered by the first scene's hold.
- Assets: two valid 1280×720 PNG programmatic graphics, both visibly labeled SYNTHETIC TEST ONLY. SHA-256 values: AS001 76816d7bb9d44175b37afcf380451db9d8ed96c983c28372567ae2c1cbbab9c1; AS002 22783571964f5ac83934c09a0cc44bb9d45bf44b9bccca6c910598d7e9e44ed0.
- Motion: HOLD/STATIC for both scenes; no I2V prompt and no generated video.
- Local checks: FFprobe, PNG decoding, asset/audio hashes, model-lock consistency, scene time bounds, transcript references, ZIP integrity and post-extraction hashes all passed.
- ZIP: 43 files, 385,555 bytes; SHA-256 693715a2e04b5369cf59341a2e2052fce8cdcbca42687b063ea98d01dd823012.

This local package is a contract-shaped fixture and was not run through the repository Core exporter or the exact external Preflight. It has no real research, no publication rights clearance, no human approvals, and no final render. Its B→C production eligibility remains false. The ZIP is attached to the conversation for inspection; it is not committed as production data.
