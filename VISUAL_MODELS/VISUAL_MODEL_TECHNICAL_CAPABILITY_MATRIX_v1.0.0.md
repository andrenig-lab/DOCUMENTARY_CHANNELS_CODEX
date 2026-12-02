# Visual Model — Technical Capability Matrix

**Version:** 1.0.0  
**Source:** `VISUAL_MODELS_TECHNICAL_SUPPORT.md` supplied in the project handoff  
**Purpose:** distinguish model recognition from real renderer capability.

## Current evidence from supplied technical support

| Model | Catalog recognition | Dedicated renderer template | Effective support described | Test evidence described |
|---|---|---|---|---|
| ARCHIVAL_INVESTIGATION | Yes | No independent renderer | Approved still/video, supported composition/layers, limited camera | Catalog/renderer unit test + 1s smoke |
| CARTOGRAPHIC_EDITORIAL | Yes | No specialized cartographic renderer | Supplied map asset and supported composition; no GIS/dynamic routes | Catalog/renderer unit test + 1s smoke |
| PAPER_COLLAGE_DOCUMENTARY | Yes | No independent renderer | Explicitly described images/cutouts/layers; does not generate complex cutouts/textures by itself | Catalog/renderer unit test + 1s smoke |
| MIXED_MEDIA_MOTION_GRAPHICS | Yes | No independent renderer | Graphic layers, text/shape, approved image/video; no arbitrary vector animation in the documented renderer | Catalog/renderer unit test + 1s smoke |
| CINEMATIC_PAPER_DIORAMA | Yes | No 3D renderer | Supplied still/clip, 2D layers and limited 2D camera; no generated real 3D/parallax | Catalog/renderer unit test + 1s smoke |

## What the five-model smoke test proves

The supplied report states that five independent synthetic packages, each containing one PNG, one 1-second WAV, one approved scene, one asset and one official model ID, produced MP4 and `RENDERED_QC_PASSED` with the active renderer.

This proves basic pipeline acceptance/execution for each model ID. It does **not** prove:
- aesthetic fidelity to each model;
- complex investigative boards;
- dynamic GIS/routes;
- advanced paper cutout/texture generation;
- arbitrary vector motion graphics;
- true 3D diorama geometry, lighting or camera;
- quality of a real episode.

## Engineering implications

1. Model recognition is metadata/catalog support, not a complete visual implementation.
2. Mixed Media requires a dedicated procedural motion-graphics implementation for arbitrary vector/typography/data animation; the documented active renderer does not prove that capability.
3. Diorama needs a real 3D path (for example Blender or Three.js) for true geometry, lighting, occlusion and camera travel. 2.5D is a distinct limited mode and must not be described as full 3D.
4. Cartographic Editorial needs verified geographic data and a map-production path for dynamic routes; a supplied static map asset is not dynamic GIS support.
5. Paper Collage needs an asset-layering/segmentation pipeline; the renderer does not create sophisticated cutouts on its own.
6. Each capability must be probed and tested on the actual execution host before the visual planner can mark it available.

## Required future capability registry fields

For each engine/provider capability record:
- capability ID and contract version;
- engine/provider name and version;
- platform/OS and hardware tested;
- status: PLANNED, DECLARED, INSTALLED, SMOKE_TESTED, INTEGRATION_TESTED, PRODUCTION_VERIFIED;
- supported inputs/outputs and limits;
- alpha/mask/layer support;
- spatial mode: 2D, 2.5D or 3D;
- resolution, FPS, duration and codec constraints;
- cost/credits/quota when known;
- rights/retention notes;
- evidence artifact, test date and responsible actor;
- known failures and fallback policy.

No fallback may silently change the selected model's required visual properties.
