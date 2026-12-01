---
name: layer-extraction
description: Separates approved image elements into independently compositable layers using masks, segmentation and alpha processing. Use when FASE B requires independent object movement or layered 2D/2.5D composition.
---

# Layer Extraction

## Purpose

Prepare approved stills and generated assets for independent composition. Do not assume a source image contains editable layers or true alpha transparency.

## Read first

- Root `AGENTS.md`.
- Approved scene/layer plan.
- Asset provenance and approval record.
- Current image-processing tool capability evidence.

## Preconditions

- Source image is approved for use.
- Scene identifies which elements need independent movement.
- Required layer boundaries and occlusion behavior are specified.
- Source hash and original file are preserved.

## Workflow

1. Inspect source dimensions, color mode, alpha channel and image integrity.
2. Determine whether elements are already separate files, require segmentation, or cannot be reliably separated.
3. Create masks/cutouts using an available segmentation/background-removal tool or a documented local workflow.
4. Preserve original pixels and create alpha PNG/WebP or another explicitly supported format.
5. Inspect edge quality at full resolution and against intended backgrounds.
6. Check halos, color spill, missing shadows, holes, lost fine details, hair/fiber/paper-edge damage and occlusion.
7. Create separate layer files and a layer manifest with ID, source hash, alpha status, z-order, bounds, pivot/anchor, intended position and movement constraints.
8. Reconstruct contact shadows separately where needed; do not invent source details.
9. Register output hashes and link every layer to its source asset and scene.
10. Mark extraction result as GENERATED/PENDING_REVIEW; approval remains explicit.

## Important constraints

- Green-screen chroma key is not the default for paper textures, shadows, fibers or fine edges.
- Do not claim transparency unless the output file has a real alpha channel and has been verified.
- If separation quality is inadequate, request a separately generated foreground asset or a revised still.
- A 2D cutout is not a 3D object. Do not infer hidden geometry from a flat image.
- Do not alter documentary evidence or remove context in a way that changes its meaning.

## Output

Deliver original asset reference, extracted layers, masks, layer manifest, edge-QC report, hashes and unresolved limitations.

## Validation and acceptance

For each extracted layer, verify pixel dimensions against the source canvas, alpha-channel presence or explicit mask reference, non-empty foreground bounds, edge halos/fringing, holes, unwanted background remnants, subject integrity and alignment with the original plate. Record extraction method, tool/version, source hash, output hash, mask/alpha status and reviewer result. A layer is not animation-ready merely because it is a PNG.

## Example and acceptance test

Given one opaque image containing a paper document in front of a textured desk, create a foreground cutout and a background plate. The test passes only if the document remains complete, desk texture is plausibly reconstructed or explicitly marked as requiring paint/repair, the cutout aligns at the original coordinates, and edge inspection at 100% reveals no unacceptable halo. If a trustworthy separation is impossible, retain the original composite and report the limitation.

## Failure and recovery

Stop when segmentation removes meaningful subject detail, leaves destructive halos, changes documentary text, or produces a mask that cannot support the planned motion. Do not claim native layered source files when only an opaque image was supplied. Escalate for a better source, manual mask, alternate extraction method or revised motion plan.
