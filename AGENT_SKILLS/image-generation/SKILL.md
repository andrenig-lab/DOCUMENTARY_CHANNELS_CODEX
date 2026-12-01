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

## Google Flow provider notes

Flow browser/MCP integration is optional and may be unofficial UI automation. Inspect the exact MCP repository, code, license, maintenance and permissions before use. Do not export browser cookies or credentials. Do not assume an official public Flow API or stable UI. Stop if authentication/UI changes break the workflow.

## Output

Return prompt manifest, provider/job IDs, output asset files, hashes, dimensions, usage/cost evidence, warnings and review status. Distinguish GENERATED from APPROVED.

## Failure handling

Do not silently substitute another model/provider, change aspect ratio or relax factual constraints. Report provider failures, quota exhaustion, malformed outputs and unsupported transparency. Retry only transient failures within the bounded cost policy.
