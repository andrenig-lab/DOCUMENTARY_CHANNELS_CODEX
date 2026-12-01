# Vox B→C Exporter v1.0.0 — Synthetic Test Report

**Classification:** synthetic fixture validation only.  
**No real episode was exported or approved.**

## 1. Test inventory

The exporter-specific test module is `CORE/tests/test_vox_export.py`.

| # | Test | Expected result |
|---:|---|---|
| 1 | Read-only dry-run with shared asset | Ready status; source files unchanged; N:N link detected |
| 2 | Build delivery ZIP | Synthetic package passes repository B→C validator; sidecar paths and shared-asset relation exist |
| 3 | Deterministic export | Identical source/config produce identical ZIP hashes |
| 4 | Missing editorial gate | Block |
| 5 | Image approval hash mismatch | Block |
| 6 | Narration differs from referenced transcript segments | Block |
| 7 | Missing chapter WAV | Block |
| 8 | Non-WAV chapter audio | Block in v1.0.0 |
| 9 | Unresolved rights on non-fixture source | Block |
| 10 | Transcript segment outside scene timing | Block |
| 11 | Transcript segment not assigned to any scene | Block |
| 12 | Existing output path | Refuse overwrite |

The fixture includes two scenes sharing one image asset, a measured four-second WAV, explicit transcript segment IDs, a source register, approval records and a continuity sidecar. All fixture content is synthetic and labelled as such.

## 2. Full Core CI

On commit `20b0cd896aec525f0530b1eedc53a01d36dc0627`:

- Core tests: **51/51 passed** on Ubuntu Python 3.12.
- Core tests: **51/51 passed** on Windows Python 3.12.
- Core wheel build: passed.
- Wheel package audit: passed; confirmed the distributable includes the four adapter modules, including `vox_bc_export.py`.
- Agent Skills Validation: passed.

CI:
- Core: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46558990872
- Agent Skills: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46558990975

## 3. What these tests establish

They establish deterministic package construction, fail-closed approval and rights gates, WAV duration measurement, hash integrity, explicit transcript-to-scene mapping, safe asset linking, source-byte immutability, sidecar preservation, repository validator compatibility and adapter packaging.

## 4. What they do not establish

They do not establish:
- that any real episode has final editorial approval or locked audio;
- that a real narration transcript matches the recorded waveform;
- that the target Windows installation contains the exact inspected FASE C package versions;
- that the generated package has been run through the user's installed Preflight/Importer/Execution Core;
- that visual specs are sufficient for a particular engine;
- that animation, rendering, muxing or final audiovisual QC works.

The exporter invokes the repository's Vox B→C validator on its output. The actual external FASE C Preflight v0.2.2 and Execution Core v0.1.0 remain separate homologation targets.

## 5. Production gate

No production ZIP should be created until the actual episode has:
- Phase A editorial approval;
- final recorded chapter WAVs;
- final transcript timestamps aligned to those WAVs;
- approved Visual Planning v2.0.0 scene plan;
- final content-hash-bound image approvals;
- resolved source/provenance and rights records;
- explicit final B→C handoff approval.

Synthetic fixture mode must never be used for production.
