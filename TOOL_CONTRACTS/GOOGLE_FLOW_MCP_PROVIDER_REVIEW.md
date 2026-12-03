# Google Flow MCP — Provider Review and Phase Mapping

**Updated:** 2026-12-03
**User-selected repository:** [GTAI-1/flow-mcp](https://github.com/GTAI-1/flow-mcp)
**Decision:** use this repository as the selected Google Flow MCP candidate for the local Codex environment.
**Installation/build/configuration/runtime connection:** VERIFIED in the Windows/Codex environment; one standard static image generation completed on 2026-12-03. Google age verification remains unconfirmed.

## 1. Non-negotiable phase ownership

The MCP provider does not change DOCUMENTARY_CHANNELS phase order or ownership.

- **FASE A — Editorial production:** owns research, thesis, evidence, claims, chronology, narrative architecture, script, narration generation, narration review and final approval.
- **FASE B — Planned visual assembly:** owns visual interpretation and visual production planning. It receives approved, immutable narration and plans scenes, visual identity, assets, compositions, prompts and visual approvals. Google Flow/Nano Banana belongs here as an image-generation provider.
- **FASE C — Technical execution:** consumes approved editorial and visual packages for intake, validation, alignment, assembly, animation, rendering and technical QC. It does not generate or revise the approved narration.

Approved narration/audio is immutable. Never cut, accelerate, stretch, shorten, reorder, replace or rewrite it to fit visuals. A changed narration requires a new FASE A version and approval.

## 2. Selected provider: GTAI-1/flow-mcp

The user explicitly selected https://github.com/GTAI-1/flow-mcp to replace the previously considered Flow MCP repository. Do not silently substitute another provider.

### FASE B image scope

Intended use:
- standard Google Flow image composer only;
- static image generation;
- visible Nano Banana model selection;
- `flow_generate` with `type: "image"`;
- `max_credits: 0`;
- download original output;
- transfer to Asset Intelligence with `AI_GENERATED` / `PENDING_REVIEW`.

Out of scope unless separately authorized:
- Flow Agent and `flow_agent_images`;
- video generation, image-to-video, continuation, editing or any video tool;
- Flow-native narration;
- upload/account-management/character tools;
- any operation with uncertain or non-zero Flow credit cost.

A parameter cap is a guard, not proof of zero cost. Stop if the MCP cannot read the visible quote or if the UI/model/mode differs from the approved standard image composer.

## 3. Google Flow access record — corrected

### Mandatory pre-generation audio gate

Any FASE B visual planning, prompt batch or Google Flow image submission requires a released WhisperX package for the episode's current approved audio. The technical operator runs the actual-audio transcription/alignment before B starts; FASE A owns script/audio discrepancy decisions. The project batch bridge validates the package at initialization and again before each `flow_generate` request. Raw provider calls outside this project path do not carry a WhisperX package parameter, so agents must not call `flow_generate` directly; use `scripts/flow_image_batches.py` and its gated journal path. This precondition does not itself authorize generation or override image/credit approval.

- The prior statement that the project operator was 13–17 came from a previous assistant session context. It was not established by project files or independently verified operator identity and must not be treated as a project-wide fact.
- The user reports that current OpenAI account settings show 18+. This is OpenAI account classification only.
- The user logged in directly to the official Google Flow site and saw the authenticated project list. Flow access was therefore allowed at that observed time.
- On 2026-12-03, the connected MCP completed one standard static image job (`done`); operational access was therefore demonstrated at that time.
- Google did not explicitly display an age-verification result in the observed page. Google-verified age remains **PENDING / unconfirmed**.
- Brazil appears on Google's supported-region list; this does not prove the actual account region.
- Do not infer Google's age-verification status from OpenAI settings or successful page access.

## 4. Google AI Studio TTS — FASE A, not FASE C

The user's established narration workflow is Google AI Studio **Gemini 2.5 Flash Preview TTS**, free tier, voice **Charon**.

Narration generation, review and approval belong to FASE A. The approved narration is then frozen and handed to FASE B as the timing and narrative reference. FASE C only consumes it.

The selected MCP repository additionally exposes:
- `flow_narrate` with `engine: "gemini"`;
- Gemini voice selection including Charon;
- a short free-text `style` direction;
- local M4A output and FFmpeg normalization;
- `flow_voices` for voice discovery.

The implementation sends a text prompt in the form `Say {style}: {text}` to the Gemini TTS API. It does not implement the full expressive-block / multi-speaker Playground UI visible in the user's screenshot. Do not claim those controls are supported by the MCP API without verifying the actual API format and behavior.

The current code has an automatic Kokoro fallback when Gemini hits quota/429. This fallback is **not acceptable for the primary approved narration** because the user's established voice is Charon and an approved voice cannot silently change. Any quota/API failure must stop and be surfaced for user decision; use the AI Studio interface manually if needed. Do not accept Kokoro as a silent replacement.

The Gemini API free tier has its own quota/terms, separate from Google Flow credits. Do not describe it as unlimited.

## 5. Voice direction metadata in FASE A

FASE A may maintain structured performance direction separately from spoken script text:
- emotion / narrative intent;
- intensity;
- intonation;
- pace;
- pauses and emphasis;
- pronunciation notes;
- changes in narrative intention across paragraphs or segments.

Such metadata guides TTS delivery but does not rewrite the approved words. Playground markers such as `[amused]` or `[laughs]` are expressive instructions, not additional spoken script text. Support for those exact tags must be verified against the selected TTS model/API before they are used in automated production.

## 6. Required narration immutability metadata

The approved FASE A narration package should carry:
- episode_id;
- script version and hash;
- narration asset ID/version;
- original approved audio file;
- SHA-256;
- duration, sample rate, channels and format;
- TTS model, voice (Charon), language and generation date;
- voice-direction metadata / settings;
- approval state and approval timestamp.

Any text, voice or audio change requires a new FASE A version and approval. FASE B/C cannot alter the approved file.

## 7. Asset lifecycle

- Flow stills: `AI_GENERATED` / `PENDING_REVIEW` until visual review/approval in FASE B.
- Narration: editorial artifact approved by FASE A; it is not a pending visual asset.
- Preserve source, prompt, settings, timestamps, original output and SHA-256.
- No generated image becomes approved automatically.

## 8. Security, cost and evidence boundaries

- Keep Google API keys, cookies, Chrome profiles and credentials outside Git and conversation messages.
- Do not expose API keys to the model or log their values.
- Use only the selected provider; no silent substitution.
- Distinguish documented code behavior, tested behavior, local installation, authenticated connection and production use.
- The repository's README/code can describe capabilities, but does not prove the user's local Windows setup or live account quota.
- A zero Flow credit setting does not prove Gemini API usage is unlimited or free of its own quota.

## 9. Sources

- Selected MCP: https://github.com/GTAI-1/flow-mcp
- Google Flow requirements: https://support.google.com/flow/answer/16353333
- Gemini speech generation: https://ai.google.dev/gemini-api/docs/speech-generation
- Gemini API pricing/quotas: https://ai.google.dev/gemini-api/docs/pricing
- Codex MCP configuration: https://developers.openai.com/codex/mcp

## 10. Windows/Codex installation and operational evidence

The installation snapshot from 2026-12-02 recorded Node.js v24.15.0, Chrome at `%ProgramFiles%\Google\Chrome\Application\chrome.exe`, checkout `%USERPROFILE%\flow-mcp` at commit `770e00181390e6a41393be6a185e49e9987fc9c6` (package 0.1.0), successful `npm install` and `npm run build`. npm reported 13 vulnerabilities (5 moderate, 7 high, 1 critical); no detailed audit or dependency update was performed. The global Codex entry points to `%USERPROFILE%\flow-mcp\dist\index.js` and allows only `flow_status`, `flow_generate`, `flow_wait`, `flow_assets` and `flow_download`, with prompt approval. The initial login/runtime checks were PENDING in that dated snapshot and were superseded by the later successful runtime test.

On 2026-12-03, the catalog exposed the five allowed tools, the local MCP/Chrome communication path responded, and `flow_status` completed. One image was generated through `flow_generate` with `type: "image"`, Nano Banana, one variant and `max_credits: 0`; job `d0a16b9f` returned `done` and reported zero credits. The downloaded original is `%USERPROFILE%\flow-mcp-out\FlowStaticImageTest_2026-12-03\scene-01.jpeg`, SHA-256 `4d5029d294fd1b0535929c336c685d5ea87e1d98780cfc7f8cbd17c359d03969`. Its existing sidecar record is `ASSET_4d5029d294fd1b053592`, with `AI_GENERATED`, `PENDING_REVIEW` and rights pending. Absolute profile paths are represented by `%USERPROFILE%` in this published branch.

This is evidence for that single operation only. It does not promise zero cost on future jobs, verify Google's age-verification state, or identify an exact model version or provider generation timestamp. No Flow Agent, video, narration or assembly tool was used. The detailed record and Asset Intelligence integration proposal are in [GOOGLE_FLOW_MCP_ASSET_INTELLIGENCE_INTEGRATION_2026-12-03.md](../DOCUMENTATION/GOOGLE_FLOW_MCP_ASSET_INTELLIGENCE_INTEGRATION_2026-12-03.md).
