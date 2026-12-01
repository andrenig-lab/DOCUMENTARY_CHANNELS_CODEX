# FASE C Renderer Adapter Contract v0.1.0

**Status:** PROPOSED — technical design only; not implemented or production-approved.  
**Phase:** FASE C — Execução Técnica.  
**Purpose:** define a fail-closed bridge from the newer Execution Core outputs to the existing Pillow + FFmpeg renderer baseline.  
**Authority:** Project Decision Ledger; active Vox B→C v1.1.0 contract remains unchanged.

## 1. Why this adapter is needed

The newer Execution Core v0.1.0 can produce a measured timeline, Asset Registry, Visual Execution Plan and Composition Manifest. The existing Pillow + FFmpeg renderer baseline consumes a normalized delivery directory, timeline, Asset Registry and optional Visual Execution Plan. It does not consume the new Composition Manifest directly.

The structured Phase B sidecar also contains richer fields than the renderer currently executes:
- nested layer `transform` and per-layer keyframes;
- multiple positioned `text_overlays[]`;
- structured camera keyframes and spatial metadata;
- animation intent records that are semantic instructions, not executable media.

The adapter must make these differences explicit. It must never silently discard, reinterpret or fabricate a visual decision.

## 2. Inputs and immutable sources

Required inputs:
1. Original B→C delivery ZIP and extracted delivery root.
2. Execution Core output workspace containing `timeline.json`, `asset_registry.json`, `visual_execution_plan.json`, `composition_manifest.json` and execution reports.
3. Validated scene-to-runtime-spec mapping and per-scene specs.
4. Project-owned B→C validation report and rights-clearance gate.
5. Pinned renderer baseline identity/version and its capability profile.

The adapter reads sources only. It must not modify:
- approved narration WAVs;
- source images/videos;
- Phase B sidecars/specs;
- the original delivery ZIP;
- source approval/provenance records.

Every generated intermediate must be written to a separate render workspace and carry source hashes.

## 3. Mandatory gates

The adapter must stop before producing renderer inputs unless all are true:

- delivery is a real episode, not `SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE`;
- project-owned `rights_clearance_gate_passed=true`;
- all assets have content-bound approval, matching SHA-256 and a resolved rights state;
- every scene is approved and references known assets;
- the episode's single locked visual model matches every scene;
- measured chapter audio and scene timing agree, with complete visual coverage and no gaps/overlaps;
- every structured spec is approved and its identity, provenance, chapter and timing match the mapping;
- all required visual features are either mapped exactly or supported by a verified renderer capability.

The external Asset Registry's `render_eligible` field alone is not rights clearance.

## 4. Proposed normalized renderer scene record

The adapter should produce a versioned, renderer-facing intermediate record with:
- `scene_id`, `chapter_id`, sequence and exact measured local/global timing;
- locked `visual_model_id` and module IDs;
- ordered layer records with source asset ID/hash, z-order, fit, opacity and resolved geometry;
- text overlay records with exact text, normalized box, z-order, alignment, style reference and overflow policy;
- camera intent and supported camera operation;
- approved animation video asset reference, if any;
- transition intent and selected supported operation;
- provenance references and source hashes;
- explicit `mapped`, `blocked` or `unsupported` status for every authored feature.

The intermediate is a translation record, not a new creative-authority document. Phase B remains the source of visual decisions.

## 5. Layer transform rules

- Preserve the original nested transform and source keyframes in provenance.
- Only map a static layer pose when the coordinate space and position/anchor semantics are explicit.
- The baseline Pillow renderer expects explicit geometry such as x/y/width/height or position/size. The adapter may convert normalized coordinates only when the source contract defines the coordinate basis and dimensions.
- If layer width/height, anchor interpretation, asset fit or coordinate basis cannot be resolved from explicit fields and verified schema semantics, block that scene. Do not guess from asset dimensions or visual appearance.
- A single static pose may map to static layer geometry; it must not be mislabeled as animated keyframe execution.
- Multiple time-separated or changing layer poses require a renderer that actually executes layer keyframes. The current Pillow + FFmpeg baseline does not claim that capability; block rather than dropping them.

## 6. Text overlay rules

- Preserve every item in `text_overlays[]` independently.
- Preserve exact text, language, source/authority, normalized placement, z-index, alignment, style reference and overflow policy.
- A style reference must resolve through an explicit approved style registry for the locked channel/model.
- `WRAP_OR_BLOCK_NO_TRUNCATION` requires measuring the rendered text against its box. If it cannot fit without truncation, block and return to visual planning.
- Do not collapse multiple overlays into one `onscreen_text` string or draw them at generic fixed positions.
- If the renderer does not implement this full contract, it is not compatible for that scene.

## 7. Camera, transitions and animation

- Map only camera families explicitly supported by the pinned renderer.
- Arbitrary camera keyframe curves require verified camera-keyframe execution; otherwise block.
- Cuts and explicit fades may map to the existing supported transitions.
- Unsupported authored transitions must block when they are essential. Do not silently replace them with cuts.
- Animation intent text is never executable media.
- An animation-plan entry may select only an explicitly approved, hash-verified video asset associated with that scene.
- Preserve the existing five-second limit for each generative I2V segment.
- Pending/unapproved animation entries block animation execution; no automatic provider calls or prompt-to-video generation.

## 8. Audio and timeline invariants

- Approved narration is immutable.
- Measure actual chapter WAV durations; use those measurements as the timing authority.
- Adapt visuals to audio. Never trim, speed up, slow down, stretch, shorten, reorder or replace source narration.
- Record source WAV hashes before and after render. They must match.
- Verify final mux duration against measured source audio within a documented tolerance.
- Any audio mismatch blocks finalization; do not auto-correct by modifying narration.

## 9. Capability model

The adapter must distinguish:
- semantic model identity from executable engine features;
- static transforms from time-varying keyframe animation;
- text overlay presence from full text-layout/overflow support;
- preserved intent from executed behavior;
- executable availability from verified implementation.

A capability may be advertised only after a test proves the renderer executes it. A binary being installed, a profile listing a feature, or a composition manifest containing the feature is not proof.

The current synthetic fixture's `COMPOSITION:SYNTHETIC_TEST_COMPOSITION` must not be used as a production capability label. Capability requirements for a real episode must derive from its approved authored spec and verified renderer needs.

## 10. Required integration tests

Before enabling any render path, tests must cover:
1. exact preservation and mapping of layer IDs, z-order, static transform, anchor and fit;
2. rejection of missing/ambiguous geometry and unsupported coordinate spaces;
3. static single-pose handling versus blocking of unsupported animated keyframes;
4. multiple text overlays with exact content, placement, z-order, style resolution and no-truncation behavior;
5. unsupported camera and transition behavior;
6. approved versus pending animation video assets and the five-second generative limit;
7. scene timing coverage against measured chapter audio;
8. rights gate false, synthetic fixture, missing approval and hash mismatch all block;
9. source ZIP, WAV and source asset bytes remain unchanged;
10. renderer output report records source hashes, renderer version, settings, warnings and final ffprobe results.

## 11. Acceptance sequence

1. Complete the official exact-source pre-render harness in a reproducible repository checkout.
2. Implement the adapter in a separate isolated branch/module; do not patch user-owned ZIPs.
3. Pass adapter unit/integration tests with synthetic data only.
4. Validate on a real approved, rights-cleared episode.
5. Run the renderer in the target Windows environment and verify the actual selected encoder/driver path.
6. Perform audiovisual QC against the approved narration and Phase B plan.
7. Only then consider the renderer path production-homologated.

## 12. Non-goals

- Does not replace B→C v1.1.0.
- Does not make the structured sidecar mandatory.
- Does not select Remotion, Blender or another engine by assumption.
- Does not claim true 3D, universal parallax, vector-rig animation or generative I2V.
- Does not authorize a synthetic or TEST_ONLY production render.
- Does not start Codex or change the user's Windows installation.

**Current decision:** keep this contract PROPOSED. The renderer baseline is a viable candidate for supported still/layer/camera/video assembly, but compatibility with the newer structured visual spec is not yet implemented or proven.
