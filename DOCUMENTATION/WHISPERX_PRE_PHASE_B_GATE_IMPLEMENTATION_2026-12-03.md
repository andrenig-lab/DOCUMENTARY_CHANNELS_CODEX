# WhisperX pre-FASE B gate — implementation record

**Date:** 2026-12-03
**Branch:** `codex/google-flow-image-batches-2026-12-03`
**Scope:** code/contracts/docs only. No production audio was processed and no provider media was generated.

## Evidence states

| Step | State | Evidence / limit |
|---|---|---|
| Hash-bound WhisperX package validator | VERIFIED | CORE test suite: 182/182 pass, including missing/changed audio, incomplete timestamps, transcript/alignment text mismatch, stale package references, grouped-phrase timing rejection and human release decisions. Tests use synthetic fixtures. |
| A→B handoff gate | VERIFIED | Core service and integration tests require locked audio, per-chapter hashes and filesystem validation of the released package. Synthetic integration only. |
| B→C package preservation/revalidation | VERIFIED | Vox export/import integration fixture confirms package references and audio hash validation. No production delivery was used. |
| Flow batch guard | VERIFIED | Bridge requires an approved package at initialization and revalidates before each image request; a changed audio hash is blocked before journal submission. Tests use mocked provider callbacks and generated no media. |
| Canonical Skill sync to Codex | VERIFIED | `scripts/sync_agent_skills.py --target codex` completed with zero conflicts. |
| Actual WhisperX transcription/alignment on received episode audio | NOT_TESTED | No production episode audio was supplied for this run. The ASR checkpoint was not loaded or downloaded. |
| Human FASE A disposition of a real transcript comparison | PENDING | Requires a real package and the editorial owner’s recorded decision. |
| Google Flow runtime/media generation/credits | NOT_TESTED | No image or video generation was started; no MCP media call or credit usage occurred. |

## Implemented path

1. FASE A supplies the locked approved script and chapter audio, with SHA-256 values and chapter text references, in the `whisperx-audio-input.schema.json` format.
2. FASE C's technical operator runs `scripts/run_whisperx_alignment.py run`. The runner preflights audio/script/text paths and hashes, chapter order, approved status and media metadata before loading WhisperX. It transcribes the received audio, aligns recognized words to the same decoded audio, and compares recognition against the approved chapter text. It does not modify audio or script.
3. An incomplete word alignment or uncertain segment remains visible and blocks release until reviewed. Script/audio differences require a human decision. Accepting audio as-is requires a new FASE A-approved script file/version/approval whose words match the recognition; the previous script reference remains preserved.
4. `scripts/run_whisperx_alignment.py release` records the decision, and `scripts/validate_whisperx_alignment.py` must return `READY_FOR_PHASE_B` against the current files. An audio byte change invalidates that package.
5. Core A→B handoff, Skill handoff, Flow batch submission, Vox exporter and Vox B→C importer revalidate the package. B→C carries the same package and source artifacts; FASE C consumes them without changing the approved narration.

The gate is a production prerequisite, but synthetic fixtures are not real transcript evidence and are never production homologation. The implementation does not enable generation by itself; Flow image approval/cost controls stay separate. Direct raw `flow_generate` calls bypass the project bridge and are prohibited by the provider contract and Skills; use the gated batch journal path.

## Verification commands

- `$env:PYTHONPATH='CORE'; python -m unittest discover -s CORE/tests -p "test_*.py"` — 182 passed.
- `$env:PYTHONPATH='CORE;ASSET_INTELLIGENCE;scripts;tests'; python -m unittest discover -s tests -p "test_*.py"` — 98 passed.
- Python compile check for the changed runner, validators, gate, adapters and bridge — passed.
- JSON syntax check — 32 schemas parsed.
- `git diff --check` — passed.
- Skill sync dry-run — no conflicts; official sync — completed.

## Remaining real-use check

For the first production use, the technical operator must run the real WhisperX pipeline on approved episode audio, record the actual WhisperX/model versions and resulting hashes, obtain FASE A's decision and validate the package before starting FASE B. Until then, actual audio transcription quality, runtime and model availability remain NOT_TESTED.
