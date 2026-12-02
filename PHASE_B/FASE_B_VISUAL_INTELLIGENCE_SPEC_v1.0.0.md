# FASE B — Visual Intelligence Specification

**Version:** 1.0.0  
**Scope:** Shared functional specification for FASE B across channels  
**Authority:** Channel-specific visual manuals and `PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md` govern visual identity  
**Status:** Consolidated from supplied Vox Phase B contract and project decisions; channel-specific adoption and runtime tests remain open

## 1. Purpose and boundaries

FASE B transforms an approved editorial package into an approved visual plan and a traceable B→C delivery.

FASE B owns:
- channel-specific visual direction and model selection/record where applicable;
- visual bible and visual grammar application;
- narration-led semantic analysis;
- chapter, sequence, beat and scene planning;
- visual function, visual claim and evidence requirement;
- visual coverage, composition and hierarchy;
- asset discovery/generation strategy and prompts;
- layer/depth plan and motion rationale;
- continuity;
- visual review, approvals and B→C handoff.

FASE B does not:
- choose or rewrite the editorial topic, thesis, claims, script or approved narration;
- change chapter structure or editorial duration without FASE A approval;
- alter audio;
- implement or claim capabilities of a rendering engine without technical verification;
- mark assets approved without explicit authorized review.

A visual inconsistency discovered during FASE B is reported to FASE A through a formal query. FASE C cannot silently change the approved scene meaning, visual claim, timing, asset reference or motion intent.

## 2. Channel-specific governance

Read `PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md` before directing an episode.

- **Global Dossiers:** use the one official model selected and locked during new-episode intake. FASE B validates and applies that lock; it does not silently reselect. FLAT VECTOR 2D is a module within MIXED MEDIA MOTION GRAPHICS.
- **Fern Channel:** visual identity is **not defined / not approved**. The four functional families in the playbook are source-derived observations only. Until a separate Fern lab defines and the user approves the identity, do not create a Fern visual bible, prompts, style selection or production handoff. The playbook is reference-only; do not force Fern into the Global Dossiers catalog.

## 3. Required A→B package

FASE B begins with a closed, approved editorial package, not an isolated topic. Expected content includes:
- episode ID, title, channel, language, platform/format and aspect ratio;
- central thesis/question and editorial promise;
- research dossier, sources and evidence;
- claim ledger and uncertainties;
- chronology and chapter architecture;
- approved final script;
- exact approved narration, chapter by chapter;
- approved audio files, normally one per chapter where applicable;
- transcript/timecodes and actual audio duration;
- rights restrictions and editorial notes.

The complete narration must be read before scene planning. Do not illustrate word-for-word mechanically. Identify changes in idea, argument, evidence, scale, mechanism, location, comparison, consequence and synthesis.

If actual audio is available, its measured duration/timebase is the temporal authority.

## 4. Narration-led visual intelligence

For each chapter, identify:
- narrative progression and key idea changes;
- claims, entities, locations, mechanisms and data;
- evidence needed to substantiate the visual;
- moments requiring explanation versus illustration or atmosphere;
- visual gaps, uncertainty and source limitations.

For each beat/scene, define:
- scene and chapter IDs;
- chapter-local start/end times;
- exact narration anchor or transcript segment;
- visual function;
- visual claim;
- evidence requirement and source links;
- hero element and supporting elements;
- composition hierarchy and negative space;
- asset type and generation/research strategy;
- background surface and foreground/layer plan;
- motion rationale, camera/motion family and intended final state;
- transition and continuity constraints;
- rights/provenance requirements;
- visual acceptance criteria.

Do not confuse chapter, sequence, beat, scene, asset, layer, animation state and render. They are separate entities.

## 5. Evidence and asset classification

Connect claim → source/evidence → asset → scene. Distinguish direct evidence, contextual reference, illustrative representation, reconstruction, generated image/video, map/cartographic source and chart/data visualization.

A generated image is not authentic archival evidence. Do not invent documents, text, numbers, people, dates, routes, borders or source material. If a scene requires a reconstruction, label it appropriately.

Every asset requires an ID, role/use, scene relation, source/provider, provenance, rights/license status, approval state and hash when available. A found asset is not necessarily downloaded, verified or licensed. Use UNKNOWN/PENDING when evidence is missing.

## 6. Image generation and layer planning

For every generated still, specify:
- subject and narrative purpose;
- composition, framing and camera/view;
- environment/background;
- channel/model style constraints;
- aspect ratio and target resolution;
- reference images and continuity constraints;
- negative constraints;
- required negative space and exact typography to add in post;
- whether it is a static hold or intended for later animation.

For stills intended for animation, design the image for the future motion before generation: initial and final states, moving and fixed elements, spatial separation, anchor points, depth, occlusion, shadows and camera path.

Do not assume image providers export true transparent layers. If independent animation is required, plan separate foreground assets or a segmentation/mask workflow. Flattened images without masks/layers cannot guarantee independent object movement.

For still-image generation, use an image-first workflow: Text-to-Image, followed by review/approval of the still when it will be used in production. Text-to-Video is not permitted. This does not make Image-to-Video the universal motion method. Select per scene among HOLD, deterministic/procedural 2D, 2.5D, true 3D, hybrid composition or selective Image-to-Video according to the locked model, narrative purpose and verified execution capability. The approved-base-image gate applies specifically to I2V requests; each I2V generation segment is limited to five seconds. Fern visual production remains blocked until its identity is defined and approved.

## 7. Motion method decision

- **HOLD / still:** when a visual supports reading, evidence or a deliberate narrative pause and motion adds no clarity.
- **Procedural motion:** preferred for precise graphics, vectors, typography, masks, layers, tables, maps, diagrams, data and controlled camera moves when the execution engine verifies support.
- **Image-to-video:** only when an approved base image exists and the required action can occur without deforming facts, text, geometry or identity, subject to the channel's clip-duration rule.
- **Hybrid:** still/photographic material plus separately composed programmatic layers, when each component has a defined source and purpose.
- **3D:** use real geometry, camera and lighting when true spatial movement, occlusion or volume is required; do not label flat zoom/parallax as full 3D.

FASE B defines desired result and constraints. FASE C verifies whether an engine can implement it.

## 8. Timing, rhythm and audio invariants

For the current Vox B→C contract:
- `timestamp_basis = CHAPTER_LOCAL_SECONDS`;
- `start_time` and `end_time` are decimal seconds relative to the chapter audio;
- `episode_offset_seconds` is the sum of measured durations of prior chapter audio files;
- actual audio duration is measured from the audio file, not estimated from script word count;
- valid scene interval: `0 <= start_time < end_time <= duration_seconds`;
- do not use `HH:MM:SS:FF` in the current CSV contract;
- approved audio must not be cut, accelerated, stretched, reordered or rewritten to fit images.

There is no fixed quota of scenes, images or animations. Coverage is determined by semantic changes and narrative needs. Long periods without visual evolution require justification; repetition of assets, framing, zoom, pan, parallax, transition or choreography to fill time is prohibited. HOLD is valid.

For the current Vox workflow, generative I2V clips are limited to five seconds. This is channel/contract-specific until adopted by shared governance.

## 9. Approval lifecycle

Known visual states include:
`NOT_STARTED`, `PENDING_RESEARCH`, `READY_FOR_PROMPT`, `PROMPTED`, `GENERATED`, `PENDING_REVIEW`, `APPROVED`, `REJECTED`, `BLOCKED`; records may also use `DRAFT`, `IN_REVIEW`, `SUPERSEDED`.

- GENERATED does not mean APPROVED.
- No process may automatically promote an image to APPROVED.
- I2V generation is blocked until the base image is explicitly approved.
- REJECTED assets cannot be silently reused.
- Approval records must identify actor, timestamp, asset/version and decision.

Use the current repository schema when present. If a required field/schema is absent, classify it as an extension proposal rather than inventing a canonical contract.

## 10. B→C delivery

The current Vox B→C candidate contract v1.1.0 documents:
- `delivery_manifest.json`;
- chapter audio;
- `scene_plan.csv`;
- `asset_manifest.csv`;
- `transcript_timestamps.csv`;
- approval log;
- continuity bible;
- source register;
- optional/extended animation plan, prompts, research, evidence and QC reports;
- visual handoff index for preserved extended artifacts.

Current contract paths and field definitions must be taken from the versioned delivery contract and field mapping. Do not infer that the preflight consumes extended files merely because they are included in the package.

Delivery status must remain draft/in_review until all required approvals are recorded. The final handoff must be versioned and include hashes, relative paths, provenance and warnings.

## 10A. Proposed scene-composition extension (not active B→C v1.1.0)

The proposed `TOOL_CONTRACTS/schemas/scene-composition.schema.json` carries scene identity, chapter-local timing, exact narration excerpt, visual intent, layer composition, motion, continuity, acceptance criteria and independent image/animation approvals. The field mapping is documented in `TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.0.0.csv`.

This schema is not required by the current delivery importer or preflight. It cannot measure audio, compare transcript text, verify image alpha, execute layers or prove engine capability. Runtime validators must enforce `0 <= start_time_local < end_time_local <= measured_chapter_duration`, exact narration correspondence, approved image hash and engine capability. Do not make this extension mandatory until representative Global Dossiers fixtures pass a versioned migration test. Fern fixtures may validate only the identity-pending block behavior until its visual identity is explicitly approved; do not fabricate Fern production fixtures.

## 11. Visual QC before handoff

- Complete semantic coverage of the approved narration.
- Correct channel-specific visual direction throughout.
- Correct claims, map geography, data and documentary provenance.
- No invented text, evidence or historical artifacts presented as authentic.
- Legible typography and safe margins.
- Coherent hierarchy, composition and continuity.
- Planned motion is possible from the assets/layers supplied.
- No unsupported assumption of alpha, segmentation, 2.5D or 3D capability.
- Rights and source records are complete or explicitly pending.
- Time ranges fit measured chapter audio.
- Explicit approvals and B→C package integrity are present.

## 12. Known implementation boundary

The existing FASE C preflight v0.2.2 is documented as checking package structure, IDs, chapter references, model consistency, numeric timestamps, approvals, file existence, hashes when supplied and safe relative paths. It does not by itself interpret animation plans, layer/camera/parallax/transitions, source licenses, audio/transcript match, actual audio duration versus scene bounds, codec/resolution/FPS or render output.

A passing preflight is not proof that a scene can be composed, animated or rendered. Report the distinction and return unsupported requirements to the owning phase.
