---
name: remotion-composition
description: Implements deterministic 2D and supported 2.5D scene compositions in Remotion from an approved scene and motion specification. Use in FASE C when Remotion is installed and required capabilities are verified.
---

# Remotion Composition

## Purpose

Build precise, repeatable compositions from approved scene plans, asset/layer manifests and engine-neutral motion specifications.

## Preconditions

- B→C package is approved.
- Selected channel visual direction is locked/approved.
- Scene and motion specifications are versioned.
- Assets exist, hashes match and rights/approval states permit use.
- Required Remotion/Node environment is installed and capability-tested.

## Workflow

1. Inspect the existing Remotion project and preserve its architecture; do not scaffold a competing project without need.
2. Map scene IDs and chapter-local timing to the actual audio/timeline contract.
3. Load assets from safe workspace-relative paths.
4. Validate image/video dimensions, alpha, duration and color properties.
5. Build reusable components for layers, text, vectors, documents, maps, charts, camera transforms and transitions as needed by the selected model.
6. Keep visual-model styling in model-specific components/tokens; do not create a generic look that collapses the five Global Dossiers models or imports them into Fern.
7. Implement deterministic animation using explicit frame/time functions, state, easing and z-order.
8. Ensure each layer's motion follows approved intent and static elements remain static.
9. Preview at reduced resolution and inspect representative frames/contact sheets.
10. Compare actual composition timing with narration/audio; never modify approved audio.
11. Render using an explicit profile and record project commit, package versions, settings and hashes.
12. Run technical and visual QC.

## Capability limits

Remotion is a code-driven composition/animation engine, not a generative image or 3D model. True 3D geometry, physically correct occlusion and spatial camera travel require an appropriate 3D engine or an explicitly limited 2.5D design. Do not claim capabilities that have not been tested in the active project/runtime.

## Output

Versioned composition source, preview, render manifest, logs, environment report and QC results. Keep generated/source assets outside code where appropriate and reference them by manifest.

## Failure handling

Stop on missing assets, invalid hashes, unsupported media, timing mismatch, renderer errors or visual QC blockers. Do not silently replace assets or simplify approved visual intent.

## Validation and acceptance

A composition preview passes only when the correct approved assets and hashes are loaded, layer order and alpha are correct, scene timing uses the active chapter/audio timebase, text stays within safe margins, motion matches the approved specification, and output frame dimensions/FPS/duration are measured. Keep a deterministic render manifest with source commit, dependencies, asset hashes and render settings. Verify approved audio is unchanged when the composition is assembled with narration.

## Example and acceptance test

Build a scene with one background plate, two independent foreground layers and one text annotation. The test passes when each foreground layer can be moved independently, the background remains stationary, z-order and overlap are intentional, the preview matches the approved storyboard, and FFprobe reports the expected preview properties.

## Failure and recovery

Stop on missing or mismatched hashes, broken alpha, incorrect timeline mapping, clipped text, unplanned camera movement or renderer errors. Do not replace missing assets with placeholders in a delivery render, downgrade a required 3D scene to flat zoom, or modify approved narration.
