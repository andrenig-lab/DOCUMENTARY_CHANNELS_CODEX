---
name: motion-design
description: Converts approved FASE B scene intent into precise, engine-neutral motion specifications for procedural 2D, 2.5D, 3D or generative-video execution. Use before implementing animation in FASE C.
---

# Motion Design

## Purpose

Translate visual and narrative intent into a precise motion plan without choosing an engine prematurely.

## Read first

- Root `AGENTS.md`.
- Channel-specific visual manual and approved scene plan.
- Asset/layer manifest and continuity references.
- `PHASE_B/IMAGE_GENERATION_AND_ANIMATION_GOVERNANCE_v1.0.0.md` when applicable.

## Required specification per animated scene

- scene/asset/layer IDs and approved source hashes;
- narration anchor and chapter-local time range;
- narrative reason for movement;
- motion family and camera family;
- spatial mode: 2D, 2.5D or 3D;
- initial state and final state;
- moving elements and elements that must remain fixed;
- position/scale/rotation/depth/opacity or geometry parameters as applicable;
- duration, easing and synchronization anchors;
- occlusion, collision/contact and lighting constraints;
- transition and continuity with adjacent scenes;
- acceptable tolerances and visual QC criteria;
- whether a static HOLD is preferable.

## Method selection

- Use deterministic 2D code for vectors, text, diagrams, maps, charts, masks and exact layer movement.
- Use 2.5D only when layers/depth information are available and occlusion/parallax can be controlled.
- Use a real 3D engine for geometry, perspective changes, true camera travel and lighting.
- Use generative image-to-video only when a still is approved and the required motion cannot be adequately reproduced procedurally or is explicitly required by the channel/model direction.

Do not treat image-to-video as the universal foundation. Do not use generative video to animate facts, labels, maps or document text when it may deform them.

## Rules

- Motion must add comprehension, emphasis, spatial orientation, narrative progression or continuity.
- Avoid repetitive zooms, pans, parallax and generic pop-ins.
- HOLD is a valid designed state.
- Do not change approved narration timing.
- Do not silently downgrade required 3D to a 2D zoom or required layer movement to a flattened composite.
- Apply channel-specific duration restrictions; current Vox generative clips are capped at five seconds.

## Output

A versioned engine-neutral motion specification and capability requirements for FASE C. Do not write engine-specific code in the visual plan unless explicitly requested as a technical implementation task.

## Validation and acceptance

Every animated scene specification must state the narrative reason for movement, start/end states, target elements, timing anchor, duration, trajectory/easing intent, depth/parallax requirement, occlusion constraints, loop/hold behavior and a measurable visual acceptance criterion. Static elements must be explicitly identified when motion is not required. Validate that motion does not obscure text/evidence, create false spatial relationships or imply unsupported causality.

## Example and acceptance test

For a sourced document, keep the page geometry static while animating a restrained highlight over one cited paragraph, synchronized to the matching narration phrase. The test passes when the highlight begins and ends on the correct phrase, does not cover the text, and the rest of the composition remains stable.

## Failure and recovery

Reject motion that has no narrative purpose, conflicts with the approved visual model, changes the apparent meaning of evidence, causes distracting repetition or cannot be synchronized to the approved timeline. Return ambiguous intent to FASE B; do not invent camera commands from descriptive prose.
