# Vox B→C Exporter v1.1.0 — Synthetic Test Report

**Classification:** synthetic fixtures only. No real episode was exported or approved.  
**Code under test:** Exporter v1.1.0 with Phase B visual taxonomy v1.0.0 and validated A→B handoff provenance.

## 1. New v1.1 regression coverage

The exporter-specific suite in `CORE/tests/test_vox_export.py` now covers:
- valid A→B envelope is validated and its `channel_id`/`handoff_id` are copied into the delivery manifest;
- original `handoff/a_to_b_handoff.json` is retained in the output package;
- missing A→B envelope blocks export;
- A→B episode ID mismatch blocks export;
- missing/blank channel ID blocks export;
- unknown visual function blocks export;
- unknown visual method blocks export;
- unknown non-empty motion type blocks export;
- legacy `motion_type=NONE` is accepted as absence of motion.

The existing exporter checks remain: read-only dry-run, deterministic ZIP, explicit approval gates, WAV measurement, narration/transcript matching, image-approval hash binding, source rights/provenance, N:N asset links, missing audio, non-WAV rejection, unassigned transcript rejection and no-overwrite behavior.

## 2. Full Core CI

At commit `51838da8b33e7cf724be4ebd1492480ea152aba2`:
- Ubuntu Python 3.12: **60/60 tests passed**.
- Windows Python 3.12: **60/60 tests passed**.
- Core wheel build: passed on both platforms.
- Wheel package audit: `CORE_WHEEL_PACKAGE_AUDIT=PASS`, 4 adapters included.
- Agent Skills Validation: passed.

Core CI: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46564480332  
Agent Skills CI: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46564480317

Final documentation/reconciliation CI at commit `20ed7c6ca17382ad98a86a4e3bcf23a578d94f08` also passed:
- Core: 60/60 on Ubuntu and 60/60 on Windows; wheel audit passed on both: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46564775542
- Agent Skills Validation: passed: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46564775426

## 3. Provenance behavior verified

The synthetic fixture includes a complete A→B handoff envelope:
- `from_phase=A`, `to_phase=B`;
- `editorial_package_status=APPROVED_FOR_PHASE_B`;
- matching `episode_id`;
- non-empty `channel_id` and `handoff_id`;
- required editorial package fields and locked-audio metadata.

Exporter v1.1 uses Core `validate_handoff()`; it does not infer channel identity from the project ID or selected visual model. The original envelope is copied into the ZIP, and its SHA-256 is recorded in `handoff_audit.json`.

## 4. Taxonomy behavior verified

The adapter enforces:
- 12 canonical visual functions;
- 9 canonical visual methods;
- 15 documented requested-motion values;
- `NONE` as a legacy absence marker only.

Unknown function, method or non-empty motion values fail closed.

## 5. What remains unproven

These tests do not establish:
- real A→B handoff data from a production episode;
- the actual channel registry/ID value for a future episode;
- user Windows installation compatibility;
- animation provider execution, render adapter fidelity, mux or final audiovisual QC;
- production approval or legal rights clearance.

The active Vox B→C v1.1.0 candidate remains the delivery contract. Exporter v1.1 adds provenance metadata and retains the original envelope but does not render or animate.
