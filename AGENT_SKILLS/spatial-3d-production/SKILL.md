---
name: spatial-3d-production
description: Builds true 3D or explicitly scoped 2.5D scenes for approved documentary visuals requiring geometry, depth, lighting, occlusion or camera travel. Use for Cinematic Paper Diorama or other scenes whose approved requirements exceed flat 2D composition.
---

# Spatial 3D Production

## Purpose

Implement spatial scenes only when the approved visual plan requires depth properties that cannot be achieved faithfully with a 2D composition.

## Preconditions

- Scene's required spatial mode is explicitly declared: 2D, 2.5D or 3D.
- Assets, references, scale, camera intent and acceptance criteria are approved.
- Blender/Three.js or another 3D engine is installed and its capabilities are verified on the target host.
- Resource/render budget is approved.

## Choose the correct mode

- **2D:** flat layers with image-plane movement only.
- **2.5D:** separate planes/depth maps with limited parallax and explicitly bounded occlusion.
- **3D:** actual geometry, materials, lighting, camera and spatial relationships.

Never label a flat zoom or 2.5D parallax as full 3D. Never silently downgrade a scene that requires true 3D.

## Workflow

1. Read the selected channel/model manual and scene specification.
2. Define scene scale, coordinate system, camera path, focal length/projection, depth layers, lighting and object interactions.
3. Identify which geometry can be generated, modeled procedurally or imported from verified assets.
4. Preserve documentary/reference geometry where accuracy matters; label illustrative reconstruction appropriately.
5. Build a minimal scene and test camera/occlusion before adding detail.
6. Validate scale, shadows, contact, clipping, perspective and temporal stability.
7. Render a low-resolution preview and inspect the complete camera path.
8. Record engine version, scene file, dependencies, render settings, hashes and QC.
9. Integrate output into the episode timeline without altering narration.

## Performance

Probe actual CPU/GPU, VRAM, memory and renderer support. Do not assume the user's GTX 970 supports modern GPU render paths or that a cloud agent can access local hardware. Provide a verified CPU fallback only when performance and output are acceptable.

## Output

Scene/project files, source asset manifest, camera/motion specification, preview, render output, performance/environment report and spatial QC.

## Validation and acceptance

The scene must declare 2D, 2.5D or true 3D before implementation. For 2.5D, document plane depths, parallax limits and known occlusion compromises. For 3D, validate actual geometry, materials, lighting, camera projection, object scale, contact/shadows, clipping and temporal stability. Record engine/version, scene file, dependencies, render profile, performance measurements and a preview covering the complete camera path.

## Example and acceptance test

For a paper diorama scene, build a minimal foreground/midground/background arrangement with real geometry or explicitly named image planes. The test passes only when camera movement produces the intended depth separation, occlusion remains plausible, shadows/contact are stable and the scene is honestly labeled 2.5D or 3D according to what was implemented.

## Failure and recovery

Do not claim true 3D when only flat layers move. Stop if the target host cannot render the required scene within approved resource limits or if depth/occlusion artifacts undermine the intended meaning. Report the measured limitation and request an approved redesign; never silently downgrade.
