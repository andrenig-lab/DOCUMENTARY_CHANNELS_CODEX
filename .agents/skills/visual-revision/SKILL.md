---
name: visual-revision
description: Converts user feedback on a rendered scene into precise, traceable visual parameter changes, previews and QC without changing editorial content or approved audio. Use for iterative scene corrections such as moving, resizing, rotating, emphasizing or adjusting motion of an element.
---

# Visual Revision

## Purpose

Let the user direct visual corrections in natural language while the agent translates feedback into precise, reversible scene changes.

Examples:
- "Move the document a little to the right."
- "Make the red line appear more slowly."
- "Keep the camera still but make the photograph vibrate briefly."
- "Reduce the shadow and move the object behind the map."

## Preconditions

- Episode, scene and current render/preview are identified.
- The current approved scene plan, composition manifest and layer IDs are available.
- The feedback does not require changing editorial meaning, selected visual model or approved narration.
- The requested effect is supported by a verified engine capability.

If the user refers to an element ambiguously, ask one focused clarification or show the current layer names/preview for selection.

## Workflow

1. Identify scene_id, target layer/object and current composition version.
2. Translate qualitative language into explicit parameters: position, scale, rotation, opacity, timing, duration, amplitude, frequency, easing, z-order, camera state or shadow.
3. Preserve the original approved composition as a versioned baseline.
4. Record a proposed change set with old value, new value, reason and affected frames/time range.
5. Check selected model grammar and continuity constraints.
6. Verify engine capability. Do not claim a 3D movement, mask, vibration or easing mode if the current engine cannot execute it.
7. Apply the smallest change that satisfies the request.
8. Render a preview for the affected scene/segment.
9. Inspect the preview against the requested correction and surrounding scene continuity.
10. Present the preview and concise change summary for user approval.
11. Commit the change as a new composition version only after approval.

## Translation examples

- "A little to the right" → propose a small relative x-offset, then show preview; do not invent a large arbitrary movement.
- "Vibrate briefly" → specify target layer, start time, duration, amplitude and frequency; ensure the effect does not harm legibility.
- "More subtle" → reduce the parameter with the strongest perceptual effect and preview; do not change unrelated elements.
- "Camera should not move" → enforce STATIC/HOLD camera while allowing explicitly requested object animation.

## Constraints

- Never alter narration/audio or its timing.
- Never change episode model or channel identity to solve a local composition issue.
- Do not rebuild the entire scene when a local parameter change is sufficient.
- Do not overwrite approved source assets; preserve originals and version derivatives.
- If a request contradicts the approved visual plan, ask whether the user is authorizing a plan revision.
- If engine capability is unavailable, explain the limitation and propose an honest supported alternative.

## Output

Versioned change set, modified composition source/parameters, preview, QC notes, affected scene/layer IDs and approval state.

## Validation and acceptance

A revision request must be translated into a bounded change set containing target episode/scene/layer IDs, requested property, current value when known, proposed value, reason, affected dependencies and approval requirement. Preserve the previous version and compare before/after previews. Accept only when the requested change is visible, unrelated approved elements remain stable, timing/audio and model lock are unchanged, and the authorized reviewer approves the new version.

## Example and acceptance test

Translate “make the highlighted document easier to read without changing the camera move” into a text/contrast/scale revision for the named document layer, with camera path explicitly locked. The test passes when the preview improves readability and the camera timing and all unrelated layers remain unchanged.

## Failure and recovery

Ask for clarification only when target or requested change cannot be resolved from the scene context. Reject revisions that alter editorial meaning, factual evidence, locked model, approved narration or unrelated scenes without the owning phase's approval. Never overwrite the prior approved version.
