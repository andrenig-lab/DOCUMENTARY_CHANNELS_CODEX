---
name: gd-cinematic-paper-diorama
description: Applies the CINEMATIC PAPER DIORAMA visual grammar to a Global Dossiers episode already locked to that model. Use for miniature paper worlds, layered sets, spatial depth, lighting and camera travel.
---

# Global Dossiers — CINEMATIC PAPER DIORAMA

Read `VISUAL_MODELS/GLOBAL_DOSSIERS/MODELS/05_CINEMATIC_PAPER_DIORAMA.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS_VISUAL_MODELS_LIBRARY_v1.0.2.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS/COMPOSITION_ATLAS/05_CINEMATIC_PAPER_DIORAMA_COMPOSITIONS.md` and the channel manual. Confirm model lock `CINEMATIC_PAPER_DIORAMA`.

## Direction

Create a physically plausible miniature world with coherent depth. Define foreground, midground and background, consistent miniature scale, visible paper/cardboard thickness, volumes and physical contact. Use controlled cinematic lighting, contact shadows and depth of field.

## Choose depth mode honestly

- **2D layered still:** one flat image; only image-plane transforms are available.
- **2.5D:** separate planes/depth maps with controlled parallax and occlusion limits. Do not claim true geometry.
- **3D:** real geometry, materials, lighting and camera travel in a verified 3D engine such as Blender or Three.js.

If the approved scene requires camera travel around objects, true occlusion or changing perspective, 2D/2.5D may be insufficient. Escalate to a verified 3D path; do not silently downgrade to a zoomed still.

## Motion

Use `CAMERA_TRAVEL`, `FOCUS_SHIFT`, controlled `PARALLAX`, `REVEAL`, `HOLD`; candidate camera families include truck, dolly and limited orbit. Preserve scale, perspective, lighting and physical positions. Avoid camera clipping, perspective warping and floating objects.

## Generation and execution

Prompt for physically plausible layered paper/cardboard, distinct depth planes, coherent scale and realistic contact shadows. Generated stills are source assets, not proof of 3D structure. Separate geometry or reconstruct in a 3D scene when independent camera motion is required. I2V is limited to a specific approved action and <=5s under current Vox rules; it must not warp geometry.

## Acceptance

Perspective, scale, occlusion, lighting and contact shadows remain coherent. Depth mode is accurately declared. A flat zoom is never labeled full 3D. Required camera movement is supported by verified geometry/engine capability.

## Output

Return a spatial scene brief declaring 2.5D or true 3D, with foreground/midground/background elements, geometry or plane strategy, scale relationships, camera path, lighting/shadow intent, occlusion constraints, materials/paper treatment, motion rationale and acceptance criteria.

## Example and failure handling

Example: a layered paper reconstruction of a documented industrial site may use actual 3D geometry for the main structure and image planes for distant archival context, clearly labeling the reconstruction as illustrative. Acceptance requires stable camera movement, plausible depth/occlusion and documentary provenance for factual elements. Stop if the plan requires real geometry but only a flat zoom can be produced; do not mislabel 2.5D as 3D.
