---
name: gd-paper-collage-documentary
description: Applies the PAPER COLLAGE DOCUMENTARY visual grammar to a Global Dossiers episode already locked to that model. Use for tactile paper compositions, cutouts, documents, layered objects and controlled shadows.
---

# Global Dossiers — PAPER COLLAGE DOCUMENTARY

Read `VISUAL_MODELS/GLOBAL_DOSSIERS/MODELS/03_PAPER_COLLAGE_DOCUMENTARY.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS_VISUAL_MODELS_LIBRARY_v1.0.2.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS/COMPOSITION_ATLAS/03_PAPER_COLLAGE_COMPOSITIONS.md` and the channel manual. Confirm model lock `PAPER_COLLAGE_DOCUMENTARY`.

## Direction

Build a handcrafted editorial paper composition. Use one dominant hero element, few supporting elements, physical cutouts and deliberate negative space. Materials include cream/manila paper, fibers, cut/torn edges, tape, printed texture and controlled contact shadows. Use tan, black, halftone gray, red `#d0312d`, and mustard only when the channel reference specifies it.

## Layer planning

Specify each layer's ID, role, source, alpha/mask status, z-order, position, scale, rotation, contact/shadow relationship and movement. Do not assume a flattened image can animate independent objects. Do not assume Flow or another generator returns transparent layers. Plan separate generation or segmentation/masking when independent movement is required.

## Motion

Use `PLACE`, `REVEAL`, `COMPARE`, `BUILD`, `HOLD`; camera is normally static, with short truck left/right or restricted push-in. Move only named elements. Avoid floating paper, chaotic bulletin-board layouts, repetitive page-turns and simultaneous movement of every layer.

## Acceptance

Hero element is clear; supporting elements are limited; cutout edges and contact shadows are credible; layers are truly separable when independent animation is required; palette/materials are consistent; motion has believable contact and settling.

## Output

Return a layer plan listing the background plate, each independent foreground element, asset IDs/hashes, alpha or mask expectation, original canvas coordinates, z-order, overlap/occlusion, paper edge/shadow treatment, permitted movement and continuity constraints.

## Example and failure handling

Example: generate a desk/background plate separately from a foreground paper document and a cutout photograph, then composite them as independent layers. Acceptance requires matching style/lighting, correct alignment, verified alpha/masks and no destructive edge halos. Stop if the source is opaque and reliable separation cannot be achieved; do not claim Flow supplied native layers or use chroma key as an unverified default.
