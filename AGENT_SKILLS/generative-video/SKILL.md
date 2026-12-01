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

## Validation and acceptance

Before submission, confirm that the scene is approved for generative video, a base still is approved and its asset ID/hash match the request, the requested duration complies with channel policy, motion constraints and negative constraints are explicit, provider capability and cost/quota are verified, and the output rights/use terms are acceptable. For Global Dossiers, generated clips must not exceed the documented five-second limit. Preserve input/output hashes and job metadata; generated footage remains pending review.

## Example and acceptance test

Use one approved still as the image-to-video source for a short atmospheric motion that cannot be reproduced efficiently with deterministic transforms. The test passes only when the input hash matches the approved still, the returned clip duration is within the allowed limit, the main subject and composition remain coherent, and the clip is not represented as authentic archival footage.

## Failure and recovery

Stop if the provider changes the subject, invents documentary details, violates the motion constraints, exceeds duration/cost limits or cannot prove which input was used. Do not silently switch to text-to-video or another provider. Preserve the failed job record and return the scene to deterministic motion or visual-plan revision.
