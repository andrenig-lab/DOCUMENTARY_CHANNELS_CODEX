# Portable Agent, Skill and Tool Architecture

**Version:** 1.0.0  
**Status:** Proposed canonical architecture baseline  
**Scope:** Cross-agent orchestration and audiovisual tool integration

## 1. Objective

Make DOCUMENTARY_CHANNELS executable by different AI agents without binding editorial/visual knowledge, contracts or production logic to Codex, Claude Code, Antigravity or any single model provider.

## 2. Responsibility separation

| Layer | Owns | Must not own |
|---|---|---|
| DOCUMENTARY Core | State, entities, contracts, gates, provenance, event history | Provider-specific browser automation |
| Skills | Procedures, reasoning rules, decision criteria, expected artifacts | Secrets, long-lived credentials, hidden platform APIs |
| Tool contracts | Stable capability names, schemas, errors and guarantees | Provider implementation details |
| Provider adapters | Translate contract calls to MCP/CLI/API operations | Editorial or visual authority |
| Agent adapters | Skill discovery, MCP registration, workspace conventions | Canonical project knowledge |
| Engines | Deterministic composition, animation, processing and render | Deciding editorial truth or visual identity |

## 3. Capability contract envelope

Every tool operation should accept a versioned request envelope and return a versioned result envelope.

Request fields:
- `contract_version`
- `request_id`
- `episode_id`
- `scene_id` (when applicable)
- `operation`
- `provider_preference` (optional; never treated as guaranteed)
- `inputs`
- `constraints` (resolution, aspect ratio, duration, format, rights, quality)
- `cost_policy` (max credits/cost, approval threshold, retry budget)
- `provenance` (prompt/reference hashes and source IDs)

Result fields:
- `contract_version`
- `request_id`
- `status`: SUCCEEDED, PARTIAL, REJECTED, FAILED, NEEDS_APPROVAL
- `provider` and `provider_version` when known
- `operation_id` for asynchronous jobs
- `artifacts[]` with relative path/URI, media type, dimensions/duration, hash and metadata
- `usage` and estimated/actual cost or credits when exposed by provider
- `warnings[]`, `errors[]`
- `capability_evidence` describing what was actually supported/verified

Never fabricate provider usage, image dimensions, alpha channel, duration or successful completion. Verify downloaded outputs with local inspection tools.

## 4. Initial capability vocabulary

### Image
- `image.generate`
- `image.generate_variation`
- `image.use_reference`
- `image.inspect`
- `image.download`

### Layer and asset preparation
- `image.segment`
- `image.remove_background`
- `image.create_alpha_mask`
- `image.edge_quality_check`
- `asset.register`
- `asset.hash`
- `asset.rights_record`

### Video and animation
- `video.generate_from_image`
- `video.inspect`
- `motion.plan`
- `composition.build`
- `composition.preview`
- `render.execute`
- `render.inspect`
- `audio.verify_immutable`

This vocabulary is an internal contract proposal. It does not imply a provider currently implements every operation.

## 5. Provider model

Provider adapters declare:
- Supported operation IDs and contract versions.
- Authentication method and required scopes.
- Input/output constraints.
- Async job lifecycle and polling behavior.
- Rate limits, quotas and credit behavior.
- Rights/retention terms that are known.
- File retrieval and cleanup behavior.
- Known failure modes and browser/UI dependencies.
- Capability test date and evidence.

A browser-automation MCP for Google Flow is an optional provider adapter, not a required dependency of Core. It must use a user-authorized session, never export cookies or credentials, obey provider controls and expose UI fragility. If it breaks, the rest of the pipeline must remain usable through another image provider or manual import.

## 6. Deterministic versus generative production

Use deterministic engines for operations that require precise timing, repeatability or fine corrections:
- Remotion/React/SVG/CSS for 2D motion, typography, charts, UI-like graphics and layered compositions.
- Python for orchestration, image processing, segmentation pipelines, metadata and validation.
- FFmpeg/FFprobe for media processing, probing, muxing and supported rendering paths.
- Blender/Three.js or another verified 3D engine for true spatial geometry, lighting and camera movement.

Use generative image/video providers for visual content or motion that is not efficiently reproducible with deterministic engines. The choice is per scene and must follow the approved visual model and motion rationale.

Image-to-video is optional, not the universal foundation of every model. Generated video does not replace layered assets when independent animation or exact control is required.

## 7. Visual model isolation

The five official models remain independent:
1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

FLAT VECTOR 2D is a module within MIXED MEDIA MOTION GRAPHICS.

Shared infrastructure may provide generation, segmentation, asset management, composition, render and QC. Each model must separately define visual grammar, materials, layout, depth, lighting, camera behavior, motion, transitions, typography and acceptance criteria.

## 8. Depth and animation capability routing

- 2D: use vector/SVG/Canvas/Remotion where appropriate.
- 2.5D: use independent layers, depth maps or explicit z-order and camera transforms; validate parallax and occlusion.
- 3D: use real geometry, scene lighting, materials and camera in a verified 3D engine. A flat image with zoom is not a 3D diorama.
- Generative video: use only when the selected provider is available, rights/cost are acceptable and the generated motion passes visual QC.

The Visual Planner specifies intent and constraints. The execution layer selects a compatible engine only after capability checks. No silent downgrade from 3D to 2D or from alpha layers to opaque composites.

## 9. Cost, quota and approval policy

Before generation, calculate the requested number of outputs, expected resolution/aspect ratio, duration and provider quota/cost when known. Unknown or dynamic costs must be reported as unknown. Require user approval at configurable batch/cost thresholds. Respect free quotas as provider policies that may change; do not hard-code unverified free-tier promises.

Deduplicate identical jobs using normalized prompt, reference hashes, model/provider and generation settings. Retry only transient failures with a bounded policy.

## 10. Portability targets

- Canonical Skills: `AGENT_SKILLS/`.
- Codex: root `AGENTS.md`, supported skill discovery and MCP configuration documented separately.
- Claude Code: thin project instructions and skill/MCP setup mapping.
- Antigravity: thin workspace instructions and skill/MCP setup mapping.
- Future agents: any system able to read Markdown and invoke compatible CLI/MCP tools can consume the core documentation, even if native skill discovery differs.

Compatibility must be demonstrated per product/version; documentation format alone does not prove runtime compatibility.
