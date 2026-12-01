# Provider-Neutral Tool Contracts

**Status:** Contract design baseline v1.0.0  
**Purpose:** define stable capability interfaces between Skills/agents and actual MCP, CLI or API providers.

## Contract principle

A Skill requests a capability; it does not call a vendor-specific tool by name. A provider adapter maps the capability to real operations and declares exact support. MCP is one possible transport, not a requirement for every capability.

## Initial capability groups

- Image generation and reference conditioning.
- Image inspection and download.
- Segmentation, background removal, alpha-mask generation and edge QC.
- Asset registration, hashing, provenance and rights records.
- Video generation from an approved image.
- Motion planning and composition.
- Preview, render, media probing and QC.
- Audio integrity verification.

## Versioned envelopes

See `schemas/tool-request.schema.json`, `schemas/tool-result.schema.json`, `schemas/provider-capability.schema.json` and proposed `schemas/scene-composition.schema.json`. The scene-composition schema is not yet the active B→C contract.

The proposed scene-level mapping from Visual Planning v2 is documented in `VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.0.0.csv`. This mapping is a migration proposal; fields marked PARTIAL or EXTENSION_REQUIRED must not be treated as active renderer support.\n\nEvery operation must:
- carry a request ID and contract version;
- identify episode/scene where applicable;
- state output constraints and cost policy;
- record prompt/reference provenance;
- return explicit status and artifacts;
- expose warnings/errors and capability evidence;
- avoid reporting unavailable usage/cost/dimensions as facts.

## Provider adapter requirements

Each adapter must declare supported operations, schema versions, auth scopes, async lifecycle, quotas, costs, file handling, rights/retention notes, OS/browser dependencies, failure modes and capability-test evidence.

Do not store API keys, cookies, browser profiles or secrets in the repository.

## First planned adapters

1. Google Flow browser/MCP provider (unofficial UI automation; optional and replaceable).
2. Image processing/local Python provider (segmentation, masks, image metadata and QC).
3. Remotion composition provider (local deterministic composition).
4. Blender/Three.js spatial provider (3D scenes, subject to host verification).
5. FFmpeg/FFprobe media provider (probe, mux, encode and technical QC).

The proposed scene schema also has an optional design-time validator at `scripts/validate_scene_composition.py`. It checks chapter-local interval ordering, Global Dossiers model lock, Flat Vector module scope, asset path safety and image-to-video approval/hash gates. It does not replace the active B→C preflight, inspect media pixels, measure audio or prove renderer capability.\n\nThis list is a roadmap, not a claim that adapters are already implemented or installed.
