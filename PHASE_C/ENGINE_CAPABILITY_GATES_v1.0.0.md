# FASE C — Engine Capability Verification Gates

**Version:** 1.0.0  
**Source basis:** supplied `VISUAL_MODELS_TECHNICAL_SUPPORT.md`, `VOX_IMPORT_AND_INTEGRATION_STATUS.md`, Phase C integration audit and project decisions.

See also `PHASE_C/ACTIVE_PRODUCTION_SYSTEM_CAPABILITY_BASELINE_v1.0.2.md` for the active renderer's documented composition, camera, animation, audio, export and QC limits.\n\n## 1. Core rule

A visual model ID accepted by the catalog does not prove that the renderer can execute its full visual grammar. A synthetic smoke render proves basic pipeline execution for that model ID only. Engine selection must be based on capability evidence for the exact required operation.

## 2. Evidence levels

Use these states:
- `PLANNED`: capability is a design target only.
- `DECLARED`: engine/provider claims support, not independently tested.
- `INSTALLED`: dependency is present in the named environment.
- `SMOKE_TESTED`: minimal operation succeeded.
- `INTEGRATION_TESTED`: operation succeeded through the actual pipeline with representative inputs.
- `PRODUCTION_VERIFIED`: operation passed in the target production environment and required QC.
- `UNAVAILABLE` / `DEPRECATED`: cannot be selected.

Record engine/provider version, host OS/hardware, date, test artifact and exact supported limits.

## 3. Current model support documented in supplied audit

| Model | Current renderer support described | Not proven |
|---|---|---|
| ARCHIVAL_INVESTIGATION | Approved still/video, supported composition/layers, limited camera | Full fidelity to archival grammar; complex evidence board |
| CARTOGRAPHIC_EDITORIAL | Supplied map asset and supported composition | GIS, dynamic routes and geographic data rendering |
| PAPER_COLLAGE_DOCUMENTARY | Explicitly supplied images/cutouts/layers | Automatic complex cutout/texture generation |
| MIXED_MEDIA_MOTION_GRAPHICS | Limited graphic layers, text/shape, approved image/video | Arbitrary vector animation, full motion-graphics authoring |
| CINEMATIC_PAPER_DIORAMA | Supplied still/clip, 2D layers and limited 2D camera | Real 3D geometry, true spatial camera/parallax |

The source technical support reports five synthetic 1-second model smoke tests producing MP4 and `RENDERED_QC_PASSED`. This does not prove model aesthetic fidelity or a real episode.

## 4. Required capability routing

### Mixed Media Motion Graphics
A future dedicated implementation may use Remotion/React, SVG, CSS/Canvas and Python data preparation for exact 2D vector, typography, chart, diagram and layer animation. These capabilities must be built and tested; do not infer them from current renderer's limited shape/text support.

### Cinematic Paper Diorama
For true spatial camera travel, geometry, occlusion, perspective and lighting, require a verified 3D engine such as Blender or Three.js. 2.5D layers/parallax are acceptable only when the approved visual plan explicitly allows that limited depth mode.

### Paper Collage
Independent object motion requires separate assets or verified alpha masks/layers. The renderer does not create complex cutouts by itself.

### Cartographic Editorial
Dynamic routes require verified geographic data and a map/GIS rendering capability. A static map asset is not dynamic cartography.

### Archival Investigation
Documents and evidence require stable geometry, legibility and provenance. Do not use generative morphing on critical document text or evidence.

## 5. Execution gate

Before a scene is marked executable:
1. Parse its required capability list.
2. Query the registry for a compatible engine/provider.
3. Verify status at least `INTEGRATION_TESTED` for critical operations, or explicitly request a user-approved pilot if only smoke-tested.
4. Check OS/hardware, input formats, alpha, resolution, FPS, duration, codecs and resource requirements.
5. Check cost/quota and user approval.
6. Confirm no required visual property will be silently downgraded.
7. Record the selected engine and evidence.

If no engine meets requirements, return a technical query to FASE B. Do not change the model or visual intent automatically.

## 6. Existing Phase C limits

The supplied import/integration audit distinguishes:
- preflight validation;
- ZIP import/preservation/normalization;
- module interpretation of selected manifests/plans;
- renderer execution of supported media/layers.

A successful preflight does not prove importer/renderer execution. Extended plans, prompts, source registers or continuity documents may be preserved without being interpreted or rendered. Inspect the active Production System code and contract before claiming any field is executable.

## 7. Audio invariant

Approved audio is immutable. Timeline must use measured audio duration/timebase. If scene ranges exceed actual audio, report the mismatch; never alter audio to fit visuals.
