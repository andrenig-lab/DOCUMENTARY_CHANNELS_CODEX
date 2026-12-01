# Scene Composition Schema v1.0.0

**Status:** Superseded proposal. Retained for historical comparison; not adopted as the official B→C delivery contract. Use v1.1.0 for current design work.  
**Schema:** `schemas/scene-composition.schema.json`

## Purpose

The schema provides a structured bridge from FASE B visual intent to executable FASE C composition without binding the plan to Remotion, Blender, FFmpeg or a particular MCP provider.

It makes the following explicit:
- narrative/visual function and claim;
- evidence requirement and visual method;
- hero/supporting hierarchy;
- background surface;
- composition spatial mode (2D, 2.5D, 3D);
- individual layers, z-order, asset/source type and alpha status;
- position, anchor, depth and optional motion;
- camera and lighting intent;
- exact text overlays and their source;
- motion mode, initial/final state, element actions and static fallback;
- continuity, rights/provenance and acceptance criteria.

## Narration and timing contract

Each scene composition now carries `chapter_id`, `sequence`, `timestamp_basis`, `start_time_local`, `end_time_local` and the exact `narration_text_exact`. The current Global Dossiers/Vox basis is `CHAPTER_LOCAL_SECONDS`. Runtime validation must enforce `0 <= start_time_local < end_time_local <= measured_chapter_duration`. `episode_offset_seconds` is derived from measured preceding chapter audio and is never a substitute for local timing. The schema cannot by itself compare narration text with the approved transcript or measure audio; those remain runtime checks.

The schema also records independent image/animation approval states and the exact approved base-image asset/hash. A generated-video action must not proceed from an unapproved or changed base image.

## Critical semantics

- `VERIFIED_ALPHA` must be based on file inspection, not a prompt or provider claim.
- `MASK_REQUIRED` means the source asset is not independently compositable yet.
- `OPAQUE` means it must be treated as a full plate or processed separately.
- `2.5D` is layered depth/parallax, not true 3D geometry.
- `3D` requires a verified engine with actual geometry, camera and lighting.
- `GENERATIVE_VIDEO` is a method choice, not an automatic default.
- `HOLD` is a valid motion plan.
- Exact text/data must be sourced and should normally be composited programmatically when the engine supports it.

## Field mapping

See `VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.0.0.csv` for the proposed source-to-target mapping. Mappings marked `PARTIAL` or `EXTENSION_REQUIRED` are not executable guarantees. Preserve original source fields and report unresolved controlled-vocabulary values instead of guessing.

## Adoption path

1. Validate the schema with representative Global Dossiers scenes from each model.
2. Define a mapping from Visual Planning v2 fields and the current B→C v1.1.0 contract.
3. Preserve unknown fields and original payload.
4. Test import and interpretation in the active Production System.
5. Adopt only through a versioned contract change after compatibility tests.

Until those steps pass, the schema is an additive proposal and must not be presented as a field set already executed by FASE C.
