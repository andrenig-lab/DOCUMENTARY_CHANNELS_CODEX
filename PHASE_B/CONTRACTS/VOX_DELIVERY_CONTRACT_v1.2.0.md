# Vox B→C Delivery Contract v1.2.0 — WhisperX gated candidate

**Status:** candidate addendum to the existing Vox v1.1.0 delivery. The prior contract remains preserved for history; production intake must use this version after implementation approval.

## Required audio evidence

The package must carry `whisperx_alignment` in `delivery_manifest.json`, with the released package ID, relative path, SHA-256, `APPROVED_FOR_PHASE_B`, chapter audio hash map and approved script version. It must include the exact package and all referenced source audio, approved script/text, recognized transcript, word alignment and comparison files. Preserve the original paths and bytes. `CORE/documentary_core/adapters/vox_bc_v1_1.py::validate_delivery` revalidates those files and compares every chapter hash with the delivered audio.

Every recognized word must have its actual word-level timestamps and segment reference. Unaligned words retain missing/null timestamps and block production intake. No contract consumer may infer or fabricate timing from sentence-level transcript rows. The validated package is the same artifact consumed in B→C; it is not regenerated during export or import.

## Phase boundary

- FASE A owns the approved script/audio and disposition of discrepancies.
- FASE B may plan visuals only after the A→B WhisperX gate; B owns all visual interpretation, prompt approval and visual review.
- A FASE C technical operator runs the WhisperX audio-verification preflight before B starts; this is only a cross-phase technical gate, not authorization to begin C rendering.
- FASE C later consumes the approved B package and same WhisperX package, and remains prohibited from modifying approved narration.

If audio bytes change, package validation fails. Return the changed audio to A, rerun transcription/alignment/comparison, resolve differences, and redo affected B planning before C intake.

## Image generation gate

The Flow batch bridge requires `episode_root` and a released WhisperX package at initialization and rechecks the hash-bound package before every submission. This gate does not authorize generation, select a provider, approve visual assets or permit video. Existing image generation authorization, cost limits and human review remain separate requirements.
