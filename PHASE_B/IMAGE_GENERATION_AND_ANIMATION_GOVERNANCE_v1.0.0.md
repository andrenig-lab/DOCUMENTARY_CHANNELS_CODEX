# Image Generation and Animation Governance

**Version:** 1.0.0  
**Scope:** Global Dossiers / Vox workflow as documented in supplied project references  
**Important:** Do not apply these channel-specific rules to Fern unless its own approved manual adopts them.

## 1. Source principle

The approved visual plan determines what must be shown, why, and which asset method is appropriate. Image prompts are episode-specific adaptations of the locked model, approved narration and verified evidence—not universal prompt presets.

## 2. Prompting from narration

Read the entire final approved narration before planning scenes. Identify thesis, progression, entities, places, periods, mechanisms, data, claims and uncertainties. Group narration into visual units by changes in idea/evidence, not punctuation.

For each scene, define:
- narrative function and exact narration/timestamp covered;
- dominant visual idea and evidence required;
- asset type and source/generation method;
- composition according to the locked model;
- layers, exact onscreen text, motion intent (or HOLD), transition and continuity;
- research/approval state.

Research prompts must not invent URLs, dates, numbers, documents or citations. If evidence is missing, propose an honestly labeled editorial reconstruction.

## 3. Google Flow batch formatting

The supplied Global Dossiers decisions document this historical Flow batch convention:
- begin the batch with `INSERT ALL SCENES`;
- each prompt block begins with `SCENE 001 - ...`;
- prompts are in English and self-contained;
- separate prompt blocks with a blank line;
- preserve scene IDs;
- end with the exact file-renaming instruction agreed for that batch.

Treat this as the project's Flow workflow convention, not as an API requirement. Validate current Flow UI/MCP behavior before automating it.

## 4. Still generation and review

Separate stills intended for animation from stills intended as holds. For animatable stills, the prompt must plan the future action: positions, movable/fixed elements, negative space, depth, anchor points, shadows and intended final state.

Generation lifecycle:
`READY_FOR_PROMPT → PROMPTED → GENERATED → PENDING_REVIEW → APPROVED/REJECTED/REVISION_REQUIRED`.

A generated still is never automatically approved. Store prompt text/hash, model/provider, references, generation settings, output hash, dimensions, aspect ratio, generation time and cost/credit usage when available.

## 5. Image-to-Video base-image approval gate

For the documented Vox I2V path:
1. Generate the still.
2. Inspect factual plausibility, framing, artifacts, visual-model consistency and animation feasibility.
3. Obtain explicit approval of the exact still/version.
4. Only then prepare/submit an Image-to-Video request tied to that approved asset/hash.
5. Inspect the generated clip and approve/reject it separately.

This is an I2V-specific gate, not a requirement to use I2V for every animated scene. Motion may instead be implemented through HOLD, deterministic/procedural 2D, 2.5D, true 3D or hybrid composition when the visual plan calls for it and FASE C verifies the required capability. Those methods require an approved scene/asset plan and their own technical checks, but do not require an I2V prompt or I2V base-image gate. Text-to-Video is not authorized. Never generate I2V from an unapproved still.

## 6. I2V prompt requirements

For each approved scene:
- reconfirm scene ID, approved image ID/hash and locked visual model;
- decide whether motion adds value; HOLD is valid;
- specify one clear action, start/end state, moving target, static elements, camera, depth/parallax, duration and continuity;
- avoid moving text/documents in ways that harm legibility;
- do not invent objects, facts or intermediate states;
- avoid repeating movement in adjacent scenes without narrative reason.

Current Vox rule: each generative animation clip is no longer than five seconds. Longer scene coverage may combine holds or separate approved segments only if FASE C supports it; narration remains unchanged.

## 7. Visual audit

Audit:
- complete narration coverage and temporal continuity;
- factual fidelity and claim/source traceability;
- one locked model consistently applied;
- composition suited to narrative function;
- variety in composition, scale, pace and motion;
- legibility of text, maps, charts and documents;
- distinction between authentic archive, reference, reconstruction and AI generation;
- consistency of recurring people, objects, places, palette and materials;
- no unapproved animation;
- no audio alteration.

Classify findings: BLOCKER, MAJOR, MINOR or NOTE. Identify scene ID, evidence and required correction. A blocker prevents episode approval.

## 8. Automation boundary

An agent may automate prompt preparation, Flow UI submission, job polling, download, file naming, hashing, image inspection and package organization only when the provider adapter supports those actions and the user has authorized the account/session. Credit-consuming batches require approval according to the configured cost policy.

The agent must not mark a still approved on the user's behalf. It may prepare a contact sheet and request review. UI automation is fragile; on authentication/UI changes, stop and report.

## 9. Provider neutrality

Google Flow is one provider. Keep prompt semantics, asset records and approval lifecycle independent of the Flow MCP implementation. A different image provider must be pluggable through the provider-neutral tool contract without changing visual planning or episode data.
