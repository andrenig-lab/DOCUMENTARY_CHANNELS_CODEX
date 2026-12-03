---
name: image-generation
description: Plans, submits, tracks and organizes image-generation jobs from approved FASE B visual plans using an available authorized provider or MCP. Use for still-image generation, references, prompt batches and output registration.
---

# Image Generation

## Purpose

Generate still-image assets requested by an approved visual plan. The Skill is provider-neutral; Google Flow is an optional provider, not a hard dependency.

## Read first

- Root `AGENTS.md`.
- `TOOL_CONTRACTS/README.md`.
- `PHASE_B/IMAGE_GENERATION_AND_ANIMATION_GOVERNANCE_v1.0.0.md` for Global Dossiers/Vox.
- Selected channel/model visual manual.
- Approved scene plan, asset manifest and generation cost policy.

## Preconditions

- Episode/channel and scene IDs are known.
- Visual direction/model is approved according to channel governance.
- Prompt is tied to a scene and a defined asset role.
- Required references and rights constraints are known.
- Provider capability and user authorization are verified.
- Cost/credit threshold and batch approval are satisfied.

## Workflow

1. Read the scene's visual intent and evidence requirement.
2. Decide whether generation is appropriate; prefer a verified source asset when evidence authenticity is required.
3. Create a self-contained prompt respecting channel/model grammar, composition, aspect ratio, negative space, references and continuity.
4. If future animation is planned, specify fixed/moving elements, spatial separation, anchors, depth and final state before generation.
5. Normalize the request and hash prompt/references/settings for deduplication.
6. Check provider availability, quota, cost, accepted formats and asynchronous lifecycle.
7. Request approval before a credit-consuming batch when required.
8. Submit through the provider adapter and track job status without unbounded polling/retries.
9. Download output into the episode workspace and verify file existence, media type, dimensions, aspect ratio and SHA-256.
10. Inspect for hallucinated text, factual errors, malformed objects, identity drift, framing and style mismatch.
11. Register the asset as GENERATED/PENDING_REVIEW. Never mark it APPROVED automatically.
12. Create a contact sheet or review package for the authorized reviewer.

## Global Dossiers Google Flow batch convention

The documented Global Dossiers workflow uses `INSERT ALL SCENES`, one numbered `SCENE 001 - ...` block per scene/asset prompt, English self-contained prompts, blank lines between prompt blocks, preserved IDs and a final sequential rename instruction. The exact filename pattern must come from the approved episode naming manifest; do not invent a pattern or assume Flow preserves the requested name. Validate current Flow UI/MCP behavior and naming constraints before automating; do not treat this as a Flow API requirement.

### Persisted Flow image batches

When the approved Global Dossiers plan uses the GTAI-1 `flow-mcp` adapter, preserve the full editorial `INSERT ALL SCENES` input and parse it into structured scene prompts. `scripts/flow_image_batches.py` enforces the operational maximum of 20 scene prompts per `flow_generate` call (the installed provider source supports up to 100 scene objects per call, processed sequentially); it does not send the editorial block as one Flow prompt. A provider limit below 20 must lower the request size. Keep scene/asset IDs and exact prompt text.

#### Codex-to-MCP journal bridge

Codex is the MCP caller; Python does not spawn or emulate an MCP client. Use the staged CLI so every real MCP response is persisted before continuing:

1. Run `flow_image_batches.py init` with the original block, exact metadata, journal/output/inventory paths, confirmed model, `--episode-root` and `--whisperx-package`. Reopening must validate the original block hash, scene IDs, prompts and released audio-alignment package.
2. For each batch, run `prepare --batch-number N`. This writes `SUBMITTING` before it returns request JSON. Call the real `flow_generate` tool with those exact arguments, then write its complete MCP result envelope to a response JSON file and call `record-submit` with that file.
3. Run `wait-request`; call real `flow_wait` only with its returned job IDs. Persist every complete or partial MCP envelope using `record-wait` before polling again. Continue sequentially until each job is `done`; stop on failed, unknown, positive-credit, wrong-model or ambiguous results.
4. Run `finalize` for a completed batch. It consumes returned local paths, verifies/copies/hashes/renames each image and registers it in the sidecar. Only after this succeeds may Codex prepare the next batch. If paths are missing, inspect the actual `flow_assets` response (the installed tool returns a list of `{name, kind}`), persist it with `record-assets`, call `prepare-download`, pass only each returned `args` object to `flow_download` (keep `scene_id` for `record-download`), and persist each result; never download again when the journal says `SUBMITTING`, `DOWNLOADED` or `NEEDS_REVIEW`.

Before creating a journal or submitting any batch, require the current episode's released WhisperX package and validate it against real audio/script files. `initialize_bridge` and every `prepare` call enforce this gate; stale audio, missing word timestamps or unresolved script/audio differences block generation. This gate does not itself authorize image generation.

Use the commands in the order above; never make an independent generation call that bypasses the journal. Save MCP envelopes as UTF-8 JSON without credentials or browser data. The full user-approved batch is authorization; do not pause for per-image approval. If the platform cannot preserve a response to disk safely, stop with the journal state intact and report the limitation.

Before each tool call, persist the batch journal. Submit only `type=image`, one variant, the approved Nano Banana model confirmed in Flow, original download quality, and `max_credits: 0`. This is a provider quote ceiling, not a promise that every operation is free: stop if Flow quotes above zero, shows another model/mode, or requests an unapproved action. Do not use Flow Agent, video, image-to-video, narration, editing or assembly. Wait by returned job IDs and associate results by job ID plus the provider's scene stem/prompt, never by completion order. Do not automatically retry an ambiguous submission; set `NEEDS_REVIEW` and reconcile before resuming. The MCP's normal generation job downloads its output; use `flow_download` only for a missing/partial local download.

Copy (never move) original files to the episode output, validate the image, preserve its true extension and SHA-256, and name it `GD_[EPISODE_ID]_[SCENE_ID]_[ASSET_ROLE]_v001.[ext]` using the approved role. Write `image_generation_manifest.csv`; register a test without a real episode only in the Asset Intelligence sidecar, and use the Core adapter only with an existing episode and verified in-workspace copy. Every generated image remains `AI_GENERATED` / `PENDING_REVIEW` with pending rights. The FASE B-only `animation_manifest.csv` is additive and does not replace the active B→C interface. Compile `I2V_PROMPTS_ALL.txt` only for image-to-video scenes whose exact image hash is explicitly approved; cap each segment at five seconds. An empty prompt file is correct when no I2V scene is approved.

## Google Flow provider notes

Flow browser/MCP integration is optional and may be unofficial UI automation. Inspect the exact MCP repository, code, license, maintenance and permissions before use. Do not export browser cookies or credentials. Do not assume an official public Flow API or stable UI. Stop if authentication/UI changes break the workflow.

## Output

Return prompt manifest, provider/job IDs, output asset files, hashes, dimensions, usage/cost evidence, warnings and review status. Distinguish GENERATED from APPROVED.

## Failure handling

Do not silently substitute another model/provider, change aspect ratio or relax factual constraints. Report provider failures, quota exhaustion, malformed outputs and unsupported transparency. Retry only transient failures within the bounded cost policy.

## Validation and acceptance

A generated still is accepted for review only when its scene/asset IDs match the approved plan, the prompt and reference versions are recorded, the original output is preserved, the file opens, media type/dimensions/aspect ratio are measured, SHA-256 is recorded, and factual/style/continuity defects are inspected. Alpha must be measured from the file; never infer transparency from a checkerboard preview or provider wording. Status remains GENERATED/PENDING_REVIEW until an authorized reviewer approves it.

## Example and acceptance test

Generate one approved background plate for a scene whose foreground subject will move independently. The prompt must explicitly exclude the foreground subject and reserve the required composition space. The test passes only if the returned image is linked to the scene ID, dimensions and hash are recorded, the background contains no unintended hero subject, and the review status remains pending until human approval.

## Failure and recovery

Reject or quarantine mismatched IDs, corrupt files, unexpected dimensions, embedded text defects, factual inaccuracies, style drift or unsupported alpha. Do not retry indefinitely, change providers, spend credits or relax constraints without the applicable authorization. Preserve failed output and job metadata for diagnosis.
