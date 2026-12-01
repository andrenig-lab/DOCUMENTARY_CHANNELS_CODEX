---
name: visual-model-selector
description: Selects and locks exactly one official Global Dossiers visual model for an episode, loads its visual rules and prevents accidental mixing. Do not use this selector for Fern Channel.
---

# Global Dossiers Visual Model Selector

## Scope

This selector applies only to Global Dossiers. Fern Channel has independent visual governance and must not be forced into this catalog.

Read `VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md` before selection.

## Rule

Exactly one of the five official Global Dossiers visual models is selected for an episode. Selection is made during the new-episode intake, before topic discovery, and recorded as the episode's model lock. FASE B validates and applies that existing lock; it does not silently reselect. The lock remains in force throughout production unless formally reopened and approved.

## Official model IDs

- `ARCHIVAL_INVESTIGATION`
- `CARTOGRAPHIC_EDITORIAL`
- `PAPER_COLLAGE_DOCUMENTARY`
- `MIXED_MEDIA_MOTION_GRAPHICS`
- `CINEMATIC_PAPER_DIORAMA`

`FLAT_VECTOR_2D` is a module of `MIXED_MEDIA_MOTION_GRAPHICS`, not a sixth model.

## Selection process

1. Confirm channel is Global Dossiers.
2. Read the Global Dossiers channel profile and current model governance.
3. During intake, present the five official models and ask the user to choose one before generating topic suggestions.
4. After a topic is selected, check whether the chosen model can serve the story's evidence and communication needs.
5. If there is a mismatch, explain it and ask the user whether to keep the selected model or explicitly change it; never switch automatically.
6. Record model ID, manual version, rationale, decision actor, timestamp and approval state.
7. Lock the model in the episode record and preserve that lock through FASE A, B and C.

## Prohibited

- Do not combine multiple models as episode-level styles.
- Do not switch models scene by scene.
- Do not choose a model solely because an engine or generator is easier to use.
- Do not assume shared production infrastructure makes models visually interchangeable.
- Do not apply this selector to Fern Channel.

## Reopening a lock

A change requires an explicit user/authorized-owner decision, a new version, rationale, impact analysis on already planned scenes/assets, and a recorded approval. No automatic migration.

## Output

A model-lock record containing episode ID, channel ID, model ID, manual version, rationale, approval and constraints, created during intake and consumed unchanged by FASE B.

## Validation and failure handling

Reject an unknown model ID, a missing manual, an unapproved selection or an attempt to apply this selector to Fern. Keep the lock unchanged when inputs are incomplete. A reopened lock must retain the previous decision and record the new approval as a new version.

## Example

For a Global Dossiers episode whose core evidence is geographic movement and territorial change, compare CARTOGRAPHIC EDITORIAL against the other four manuals, document why it best serves the narrative, request approval, and only then persist the episode-level lock. This is an illustrative selection workflow, not a default recommendation.
