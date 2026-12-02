# Pipeline Integration Test Matrix — v1.0.0

**Scope:** repository-level, provider-neutral integration simulations for the portable Skill handoff, A→B adapter, Core persistence and Vox B→C delivery importer.

**Branch:** `architecture/portable-agent-skills`  
**Test suite:** `CORE/tests/test_pipeline_integration.py`  
**Execution:** GitHub Actions, Python 3.12, Windows and Ubuntu.

## 1. What this suite proves

The suite builds an isolated synthetic Global Dossiers episode and exercises the current repository components together. It does not call Codex, Claude Code, Antigravity, an image/video provider, FFmpeg, FFprobe, the user's Windows/GPU environment or the active FASE C production runner.

The tests use synthetic byte fixtures for the audio and image files. The Vox importer is called with `probe_audio=False`; therefore these tests validate package structure, declared timing bounds, byte hashes, handoff gates and preservation, but do not prove that the audio fixture is decodable media or that measured media duration agrees with the manifest.

## 2. Scenario matrix

| ID | Scenario | Expected result | Coverage |
|---|---|---|---|
| IT-01 | Approved Global Dossiers episode: A→B adapter, Skill envelope, B→C ZIP intake and Core persistence | Accept; preserve source payload, model lock, assets and audio hash | Automated |
| IT-02 | B→C package contains a pending/unapproved asset | Reject delivery | Automated |
| IT-03 | Chapter audio bytes change after editorial approval | Reject SHA-256 mismatch | Automated |
| IT-04 | Fern has no visual direction yet | Accept as undefined; reject inherited Global Dossiers model | Automated |
| IT-05 | A→B or B→C Skill handoff lacks required phase approval; FASE C tries to mutate approved narration | Reject the invalid handoffs | Automated |
| IT-06 | Scene changes the episode-locked visual model | Reject visual plan | Automated |
| IT-07 | Visual Planning v2 narration excerpt differs from normalized B→C scene text | Reject mismatch | Automated |
| IT-08 | ZIP contains a parent-directory traversal path | Reject extraction before writing outside destination | Automated |

## 3. Contract boundaries covered

- General portable Skill envelope: `scripts/validate_skill_handoff.py`.
- A→B contract adapter: `documentary_core.adapters.editorial_a_b_v1_1`.
- Core handoff persistence: `CoreService.record_handoff`.
- Visual Planning v2 field adapter and consistency check.
- Vox Delivery Contract v1.1.0 candidate importer: `documentary_core.adapters.vox_bc_v1_1`.
- Safe ZIP extraction and SHA-256 integrity checks.

The suite intentionally does not treat the Skill envelope as a replacement for the A→B or B→C phase contracts.

## 4. Explicitly not proven

| Area | Current status |
|---|---|
| Actual FASE C preflight v0.2.2 execution | Not exercised by this repository suite; the active preflight implementation is not present in this repository checkout |
| Actual FASE C delivery importer/runtime | Not invoked |
| FFprobe measurement of real WAV/MP3 media | Not exercised by synthetic fixture tests |
| Pillow/FFmpeg render | Not exercised |
| Windows machine / GPU / NVENC | Not exercised |
| Real episode ZIP from Global Dossiers | Not tested |
| Semantic correspondence between narration, transcript and waveform | Not certified |
| Visual fidelity, motion, composition, continuity and subjective QC | Not certified |
| Skill runtime inside Codex or another agent host | Not tested |

The active FASE C capability baseline documents a bounded Pillow/FFmpeg renderer and explicitly distinguishes preflight, import, interpretation and render. A passing repository-level test must not be described as production homologation.

## 5. Acceptance interpretation

A green CI run means only that the repository-level integration simulation passes on the named CI operating systems and Python version. It is not approval to merge the PR and does not close FASE C runtime or production homologation.

Before declaring the A/B/C pipeline operational, the next required evidence is:
1. A real, approved Global Dossiers delivery ZIP.
2. The exact FASE C preflight v0.2.2 implementation and invocation environment.
3. A test run against that real package, recording preflight output and preserved source hashes.
4. FFprobe measurements of real chapter audio.
5. A controlled render through the active FASE C runner, with render metadata and QC report.
6. Human review of the resulting audiovisual output.

Fern remains a separate channel with visual identity undefined. This matrix tests only that the system does not assign it a Global Dossiers visual model by assumption.
