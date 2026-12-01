---
name: generative-video
description: Generates short video motion from an approved still when procedural 2D/2.5D/3D animation is unsuitable or approved visual direction explicitly requires generative motion. Use only after image approval and provider capability/cost checks.
---

# Generative Video

## Purpose

Use generative video selectively for motion that cannot be reproduced adequately with deterministic composition or when the approved channel/model direction explicitly requires it.

## Preconditions

- Approved base still exists and its ID/hash are recorded.
- Scene and motion intent are approved.
- Channel-specific policy allows the requested generation method.
- Provider supports image-to-video for the requested input/output constraints.
- Cost, credits, quota, rights and retention implications are checked.
- User approval threshold is satisfied.

## Workflow

1. Verify the approved still and source hash.
2. Define one specific motion action, moving subject, fixed elements, camera behavior, start/end state and continuity constraints.
3. Preserve all factual details, map geometry, document text, identity and composition.
4. Check provider limits for duration, resolution, aspect ratio, references and usage.
5. Submit through the provider-neutral `video.generate_from_image` contract.
6. Track asynchronous job status with bounded polling and retries.
7. Download and probe the output; verify actual duration, dimensions, FPS, codec and file integrity.
8. Inspect frame sequence for morphing, hallucinated objects/text, identity drift, warping, flicker and discontinuity.
9. Register as GENERATED/PENDING_REVIEW; do not auto-approve.
10. Only approved clips may enter final composition.

## Channel-specific restrictions

The current Global Dossiers/Vox workflow is image-first and prohibits text-to-video. It limits each generative animation clip to five seconds. Do not generalize these rules to Fern without its own approval. Always follow the active channel contract.

## Output

Provider/job metadata, prompt and reference hashes, output file/hash, measured technical properties, usage/cost evidence, QC report and approval status.

## Prohibited

- Generating from an unapproved still.
- Inventing missing states, evidence, text, maps or factual objects.
- Using generative video to distort critical data/document/map content.
- Treating a provider's success status as visual approval.
- Retrying indefinitely or bypassing cost limits.
