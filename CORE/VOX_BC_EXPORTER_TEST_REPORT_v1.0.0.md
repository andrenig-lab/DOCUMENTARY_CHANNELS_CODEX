# Vox B→C Exporter v1.0.0 — Synthetic Test Report

**Status:** superseded by `VOX_BC_EXPORTER_TEST_REPORT_v1.1.0.md`. Historical evidence for exporter v1.0.0 only.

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

On final tested commit `cc074b64c595d9850a3cea68961b9af844e83665`:

- Core tests: **51/51 passed** on Ubuntu Python 3.12.
- Core tests: **51/51 passed** on Windows Python 3.12.
- Core wheel build and adapter package audit: passed.
- Agent Skills Validation: passed.
- CI also exported the synthetic delivery ZIP as a downloadable artifact on both operating systems.

CI:
- Core: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46560714355
- Agent Skills: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46560721277

## 3. Exact FASE C source-package integration

The exporter-generated synthetic ZIP was downloaded from the CI artifacts and run through the exact supplied source packages:

- Preflight v0.2.2 ZIP SHA-256: `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2`.
- Execution Core v0.1.0 ZIP SHA-256: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`.
- Exporter-generated delivery ZIP SHA-256: `fb122d9c4b19151ee6319f0278122bc85dbb53a4d67495dbac5420cf657b928c`.

The Linux and Windows CI jobs produced byte-identical delivery ZIPs. The exact exporter-generated package then passed the standalone Preflight and the actual Execution Core pipeline:

| Stage | Result |
|---|---|
| Standalone Preflight | `passed` |
| ZIP Importer | `IMPORTED_LEGACY_PREFLIGHT_PASSED` |
| Asset Registry | `VALIDATED` |
| Timeline Builder | `BUILT` |
| Visual Interpreter | `INTERPRETED` |
| Asset eligibility | `ASSETS_ELIGIBLE` |
| Test-only adapter | `COMPATIBLE` |
| Composition Engine | `COMPOSITION_PLAN_VALIDATED` |
| Final state | `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` |

The test-only adapter only declared the capabilities required by the synthetic fixture. It was not a renderer. The final result correctly retained `render_ready=false`.

## 4. What these tests establish

They establish deterministic cross-platform ZIP construction, safe media storage under the Importer's compression-ratio gate, fail-closed approval and rights gates, WAV duration measurement, hash integrity, explicit transcript-to-scene mapping, safe asset linking, source-byte immutability, source-sidecar preservation, repository validator compatibility, actual supplied Preflight/Importer/Execution Core compatibility for the synthetic exporter output, and adapter packaging.

## 5. What they do not establish

They do not establish:
- that any real episode has final editorial approval or locked audio;
- that a real narration transcript matches the recorded waveform;
- that the target Windows installation contains the exact inspected FASE C package versions;
- that the user's installed runtime has the same hashes as the supplied source ZIPs;
- that visual specs are sufficient for a production engine;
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
