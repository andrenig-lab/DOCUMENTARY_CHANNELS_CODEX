---
name: gd-cartographic-editorial
description: Applies the CARTOGRAPHIC EDITORIAL visual grammar to a Global Dossiers episode already locked to that model. Use for verified maps, geography, routes, borders and spatial explanations.
---

# Global Dossiers — CARTOGRAPHIC EDITORIAL

Read `VISUAL_MODELS/GLOBAL_DOSSIERS/MODELS/02_CARTOGRAPHIC_EDITORIAL.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS_VISUAL_MODELS_LIBRARY_v1.0.2.md`, `VISUAL_MODELS/GLOBAL_DOSSIERS/COMPOSITION_ATLAS/02_CARTOGRAPHIC_EDITORIAL_COMPOSITIONS.md` and the channel manual. Confirm model lock `CARTOGRAPHIC_EDITORIAL`.

## Direction

Let geography and spatial relationships drive the explanation. The editorial map must preserve verifiable orientation, scale, boundaries, routes and locations. Use clean cartography, controlled lines/areas/outlines and restrained labels. Red is reserved for meaningful routes/highlights. Insert exact labels in post where needed.

## Motion

Use `TRACE`, `REVEAL`, `COMPARE`, `BUILD`, `HOLD`. Keep projection and orientation stable. Camera may be static, use contextual pull-out or motivated push-in while retaining spatial context.

## Integrity

Never invent borders, routes, coordinates, projection or place names. A generated map-like image is not an authoritative geographic source. Verify geography from appropriate source data and preserve provenance. Do not use random generated labels.

## Generation and execution

Prompt with the verified geographic area/period, orientation, verified boundaries/routes/locations and negative space for labels. For I2V, reveal only the verified route/region in a defined direction over <=5s under current Vox rules; preserve coastlines, labels, projection and unrelated geography.

Dynamic GIS/routes require a verified data/renderer capability; a static supplied map does not prove dynamic cartography support.

## Acceptance

Geographic claims and route endpoints are verified; orientation/projection are consistent; labels are legible; route remains in context; no invented boundaries or place names.

## Output

Return a map-scene specification with source/date for geographic data, projection or map basis when relevant, geographic extent, highlighted routes/borders/locations, label hierarchy, legend, annotation rules, time context, motion rationale and measurable geographic/legibility acceptance criteria.

## Example and failure handling

Example: show a documented route between two sourced locations with a date label and a restrained animated path reveal. Acceptance requires correct geography, source/date traceability, readable labels and no implied border or route unsupported by evidence. Stop when location/date precision is uncertain or a map source cannot support the claim; query FASE A rather than inventing geography.
