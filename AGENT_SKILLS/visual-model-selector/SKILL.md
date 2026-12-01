---
name: visual-model-selector
description: Selects and locks exactly one official visual model for a documentary episode, loads its visual rules and prevents accidental mixing. Use when opening FASE B for an episode or reviewing a model-lock change.
---

# Visual Model Selector

## Rule

Exactly one of the five official visual models is selected for an episode. Selection is made once during FASE B and remains locked throughout production unless formally reopened and approved.

## Official model IDs

- `ARCHIVAL_INVESTIGATION`
- `CARTOGRAPHIC_EDITORIAL`
- `PAPER_COLLAGE_DOCUMENTARY`
- `MIXED_MEDIA_MOTION_GRAPHICS`
- `CINEMATIC_PAPER_DIORAMA`

`FLAT_VECTOR_2D` is a module of `MIXED_MEDIA_MOTION_GRAPHICS`, not a sixth model.

## Selection process

1. Read the channel-specific identity manual first.
2. Read `VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md`.
3. Evaluate the episode's narrative requirements, evidence types and visual communication needs.
4. Compare candidate models using their complete model manuals. If a full manual is missing, mark the decision provisional and do not invent its detailed grammar.
5. Recommend one model and explain the match to the episode's visual needs.
6. Record model ID, manual version, rationale, decision actor, timestamp and approval state.
7. Lock the model in the episode record.

## Prohibited

- Do not combine multiple models as episode-level styles.
- Do not switch models scene by scene.
- Do not choose a model solely because an engine or generator is easier to use.
- Do not assume shared production infrastructure makes models visually interchangeable.
- Do not reinterpret a channel identity from generic "Vox-like" or "Netflix-like" labels when a channel-specific manual exists.

## Reopening a lock

A change requires an explicit user/authorized-owner decision, a new version, rationale, impact analysis on already planned scenes/assets, and a recorded approval. No automatic migration.

## Output

A model-lock record containing episode ID, channel ID, model ID, manual version, rationale, approval and any constraints.
