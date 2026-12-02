# Google AI Studio TTS — FASE A Narration Workflow

**Status:** workflow specification  
**Phase owner:** FASE A — PRODUÇÃO EDITORIAL  
**Current user workflow:** Gemini 2.5 Flash Preview TTS, free tier, voice Charon.

## 1. Purpose

Define the narration workflow using Google AI Studio TTS and preserve the approved narration as immutable editorial truth for FASE B and FASE C.

This document does not move narration into FASE C. It does not authorize a change of model or voice.

## 2. Editorial ownership

FASE A owns:
- final spoken text;
- pronunciation and language decisions;
- performance direction;
- TTS generation;
- listening/review;
- approval and versioning of the final audio.

FASE B receives the approved narration and plans visuals around its actual content, timing, pauses and duration.

FASE C receives the approved audio and executes technical assembly. It must not cut, accelerate, stretch, shorten, reorder, replace or rewrite the approved narration to fit visuals.

## 3. Current baseline

- Provider: Google AI Studio.
- Model: Gemini 2.5 Flash Preview TTS.
- Voice: Charon.
- Access tier: user's established free-tier workflow.
- Generation interface: AI Studio TTS Playground.
- Output: narration audio reviewed and approved by the user.

Do not assume free-tier quota is unlimited. Check current account quota and Google terms when planning larger generation batches.

## 4. Voice direction layer

FASE A may prepare direction metadata separately from the exact spoken text:
- emotion / narrative intent;
- emotional intensity;
- intonation;
- pace;
- pauses;
- emphasis;
- pronunciation notes;
- speaker identity where supported.

Examples of expressive markers visible in the AI Studio Playground include `[amused]` and `[laughs]`. They are expressive directions, not text to be spoken literally. The precise supported marker vocabulary and multi-speaker behavior must follow the current Gemini TTS model/API documentation and the actual Playground controls.

Never inject unsupported tags into an automated request on the assumption that they will work. Do not let a style instruction alter factual wording or editorial claims.

## 5. Optional MCP adapter

The selected `GTAI-1/flow-mcp` repository exposes `flow_narrate` with `engine: "gemini"`, voice selection, a short `style` note and local M4A output. Its implementation uses a Gemini API key stored locally and calls the Gemini TTS API.

Current limitations identified in source:
- text input is limited to 3,000 characters by the tool schema;
- style is a single short free-text instruction;
- the request is assembled as `Say {style}: {text}`;
- it does not expose the full Playground expressive-block interface or structured multi-speaker controls;
- on Gemini quota/429 errors, the implementation automatically falls back to Kokoro.

The automatic Kokoro fallback must not be accepted for the primary narration workflow. The user's established narrator is Charon; a voice substitution would invalidate approval. A quota/API error must stop the operation and be reported. Until fallback is disabled or otherwise prevented, use the official AI Studio Playground for final approved narration rather than relying on the MCP tool for a master take.

The MCP/API key must remain local, outside Git, logs and chat. Never paste it into a conversation.

## 6. Approval and immutability contract

After the user approves a narration:
- freeze the exact script text and audio file;
- calculate and record SHA-256;
- record model, voice, language, generation timestamp, duration, sample rate, channels and format;
- record performance direction used;
- assign stable asset ID and version;
- mark editorial approval and approval timestamp.

Any correction, re-recording, different voice or regenerated segment creates a new FASE A narration version and requires renewed approval. FASE B and FASE C must never alter the approved master.

## 7. Handoff

FASE A hands off:
1. approved script text/version/hash;
2. approved narration master and hash;
3. narration metadata and voice-direction notes;
4. timing/duration information;
5. explicit approval state.

FASE B treats the audio as immutable timing reference. FASE C consumes the same approved master.

## 8. References

- Google AI Studio: https://aistudio.google.com/
- Gemini speech generation: https://ai.google.dev/gemini-api/docs/speech-generation
- Gemini API pricing: https://ai.google.dev/gemini-api/docs/pricing
- Selected MCP repository: https://github.com/GTAI-1/flow-mcp
