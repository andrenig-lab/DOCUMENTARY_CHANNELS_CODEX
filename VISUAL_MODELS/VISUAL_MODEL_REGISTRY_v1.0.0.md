# Visual Model Registry

**Version:** 1.0.0  
**Status:** Canonical registry baseline  
**Selection rule:** Exactly one model is selected and locked per episode.

## Shared rules

The registry defines independent visual systems, not presets to mix freely within an episode. The selected model owns the scene grammar and visual acceptance criteria. Shared technical infrastructure may be reused, but visual identity, composition rules and animation language must remain model-specific.

Each model manual must define: purpose, suitable narrative functions, composition grammar, palette/materials, typography, image treatment, depth model, camera language, motion vocabulary, transitions, asset-generation strategy, layering strategy, accessibility/legibility, prohibited shortcuts and QC checklist.

## Official models

### 1. ARCHIVAL INVESTIGATION

**Intent:** Present evidence, records, photographs, documents and investigative connections as a coherent documentary investigation.

**Typical building blocks:** archival photographs, documents, clippings, evidence boards, annotations, timelines and source references.

**Technical paths:** image plates and separately prepared assets; 2D/2.5D composition; Remotion motion; optional 3D only when the approved direction requires real spatial staging.

**Critical QC:** evidence legibility, provenance, chronological correctness, visual hierarchy and no invented documentary artifacts presented as authentic.

### 2. CARTOGRAPHIC EDITORIAL

**Intent:** Explain geography, movement, territorial relationships, routes, scale and spatial causality through editorial cartography.

**Typical building blocks:** maps, boundaries, labels, route lines, location markers, topographic/relief treatments, geographic comparisons and data overlays.

**Technical paths:** SVG/vector maps, GIS-derived assets where available, Remotion animation, Python data preparation and optional 3D terrain when justified.

**Critical QC:** geographic accuracy, projection/scale disclosure where relevant, route correctness, label readability and source attribution.

### 3. PAPER COLLAGE DOCUMENTARY

**Intent:** Build a tactile editorial world from paper surfaces, cutouts, photographs, documents, annotations, shadows and layered objects.

**Typical building blocks:** background plates, paper textures, isolated foreground objects, document cards, torn edges, shadows, tape, pins and editorial markings.

**Technical paths:** generated backgrounds and elements; segmentation/alpha masks; layered 2D/2.5D composition in Remotion; selective generative motion only where needed.

**Critical QC:** convincing cutout edges, consistent light/shadows, layer separation, no chroma-key damage, readable documents and visual continuity.

### 4. MIXED MEDIA MOTION GRAPHICS

**Intent:** Combine editorial imagery with designed 2D graphics, typography, diagrams, charts, shapes and explanatory motion.

**Typical building blocks:** vector shapes, kinetic typography, charts, icons, diagrams, timelines, maps, photographs and controlled transitions.

**Technical paths:** React/Remotion, SVG, CSS, Canvas and Python-generated data/assets. FLAT VECTOR 2D is a module within this model.

**Critical QC:** explanatory clarity, data accuracy, motion hierarchy, typography, consistent graphic grammar and no decorative motion that distracts from the narration.

### 5. CINEMATIC PAPER DIORAMA

**Intent:** Create a miniature physical-world illusion using paper/craft materials, layered sets, spatial depth, lighting and cinematic camera movement.

**Typical building blocks:** miniature architecture, layered paper environments, foreground/midground/background planes, volumetric-looking props, practical-style shadows and staged camera views.

**Technical paths:** 2.5D layered scenes for limited depth; real 3D geometry via Blender/Three.js or equivalent for genuine spatial camera movement, occlusion and lighting; generated plates/assets as source material.

**Critical QC:** coherent perspective, depth/occlusion, stable geometry, believable lighting/shadows, camera continuity and no false claim that a flat zoom is true 3D.

## Explicit non-model module

### FLAT VECTOR 2D

A visual module inside MIXED MEDIA MOTION GRAPHICS. It is not an independent sixth model and must not be selected as an episode-level model.

## Engine independence

No model is tied to a single generator or animation engine. Provider and engine selection happens after the model and scene requirements are approved. If an engine cannot satisfy the required visual properties, report the gap and request a compatible engine or an explicit approved simplification; never silently change the model.
