---
name: gd-mixed-media-motion-graphics
description: Applies the MIXED MEDIA MOTION GRAPHICS visual grammar to a Global Dossiers episode already locked to that model. Use for editorial 2D graphics, typography, diagrams, data, vectors and photography integrated in one coherent system.
---

# Global Dossiers — MIXED MEDIA MOTION GRAPHICS

Read `VISUAL_MODELS/GLOBAL_DOSSIERS/MODELS/04_MIXED_MEDIA_MOTION_GRAPHICS.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS/MODELS/MODULE_FLAT_VECTOR_2D.md` when applicable, the model library, `VISUAL_MODELS/GLOBAL_DOSSIERS/COMPOSITION_ATLAS/04_MIXED_MEDIA_COMPOSITIONS.md` and channel manual. Confirm model lock `MIXED_MEDIA_MOTION_GRAPHICS`.

## Direction

Explain through a coherent editorial system combining grid, hierarchy, line/weight rules, typography, data, diagrams, contextual photography and illustration. One dominant visual idea per scene. Keep contextual image and graphic layers distinct. Use a restrained palette and semantic red `#d0312d`.

## FLAT_VECTOR_2D module

Use the flat-vector module only inside this model. Use a small set of bold geometric shapes, consistent stroke widths, restrained solid palette, precise alignment and one dominant explanatory relationship. No photorealism, gradients, decorative icons or unsupported labels/data. It is not a sixth episode model.

## Procedural motion

Prefer deterministic vector/typography/data animation where exact timing and corrections matter. Candidate implementation: Remotion/React, SVG, CSS/Canvas and Python-generated data/assets, subject to actual engine capability tests. Motion families include `BUILD`, `TRANSFORM`, `TRACE`, `COMPARE`, `MASK_WIPE`, `CUT_MATCH`; camera is normally static.

## Integrity

Every chart/data value must have a source. Do not use decorative icons, unsupported numbers, generic pop on every element or repetitive zooms. A flattened graphic does not guarantee part-level animation; define separate vector objects/layers.

## Acceptance

Grid, typography, stroke widths, easing and palette are consistent; graphics explain a specific relationship; data is sourced; motion follows a readable sequence; no unnecessary camera movement or decorative clutter.

## Output

Return a scene specification identifying the explanatory problem, diagram/chart/map/document elements, data/source references, typography hierarchy, transition logic, motion states, duration and acceptance criteria. If FLAT_VECTOR_2D is selected, record it as an internal module of MIXED_MEDIA_MOTION_GRAPHICS, never as an episode-level model.

## Example and failure handling

Example: explain a multi-step financial flow with vector nodes and directional connectors, revealing one causal step at a time while preserving the source values. Acceptance requires every value/relationship to be traceable, labels legible and animation synchronized to narration. Stop when data is unsupported, visual causality is misleading or the proposed module is treated as a sixth model.
