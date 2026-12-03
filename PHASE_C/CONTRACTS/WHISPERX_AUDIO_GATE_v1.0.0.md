# WhisperX audio-validation gate v1.0.0

**Status:** candidate; technical integration tested with synthetic/hash-bound fixtures. Real-episode transcription remains unverified until a FASE C operator runs WhisperX on received production audio.

## Ownership and sequence

FASE C's technical operator runs audio validation after FASE A supplies the approved script and final chapter audio, but before FASE B begins. This is a cross-phase technical preflight only; it does not begin FASE C's production/render work. FASE A retains editorial authority and decides transcript/script discrepancies. FASE B owns visual planning and approval. Later, FASE C consumes the same released package with the approved B delivery and does not modify narration.

## Required operation

Run `scripts/run_whisperx_alignment.py run` from an episode root with a version/hash-pinned approved script and every approved chapter audio. The runner preflights every path, hash, chapter status, chapter-text hash/order and media metadata before loading a model. It transcribes actual audio with WhisperX, aligns recognized words against the same decoded audio, and compares recognized text with the approved chapter text. It does not edit audio or script.

Review uncertainty and differences. Matching/punctuation-only text requires an explicit release decision. Substantive differences block release until FASE A decides. Accepting audio as-is requires a new FASE A-approved script file/version/approval whose tokens match the recognized transcript; the package preserves the superseded script. Regenerate/return decisions keep the package blocked. Unaligned words retain null timestamps and block Phase B. Never invent timestamps.

Run `scripts/validate_whisperx_alignment.py --episode-root ... --package ... --episode-id ...`. Only `READY_FOR_PHASE_B` authorizes the A→B transition. The Core handoff, skill handoff, Flow image batch bridge, Vox exporter and Vox B→C importer independently recheck current package/audio/script/artifact hashes. B→C copies the exact released package and referenced inputs. A byte-level audio change invalidates the old alignment and visual plan.

This gate does not approve image generation, image quality, credits, video generation or visual identity. Existing FASE B approvals and provider cost controls remain separate.
