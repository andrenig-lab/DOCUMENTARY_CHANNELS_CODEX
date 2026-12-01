# Scene Composition Mapping — Gap Analysis v1.0.0

**Basis:** direct comparison of the checked-in Phase B Visual Planning v2 artifacts, the active candidate Vox B→C v1.1.0 contract, the supplied FASE C Execution Core v0.1.0 source behavior, and the proposed Scene Composition Schema v1.1.0.  
**Status:** design reconciliation; not an approved production contract.

## 1. Confirmed Phase B source fields

The inspected `scene_plan_v2.csv` declares:

`scene_id, chapter_id, sequence, timestamp_basis, start_time_local, end_time_local, episode_offset_seconds, start_time_global, end_time_global, narration_text_exact, narration_segment_ids, visual_function, visual_claim, evidence_required, visual_method, asset_ids, composition_id, visual_description, onscreen_text, model_id, continuity_refs, motion_type, motion_rationale, camera_plan, transition, image_approval_status, animation_prompt_status, research_status, notes`.

The inspected `animation_plan.csv` declares:

`scene_id, asset_id, animation_status, clip_duration_seconds, action, static_elements, camera, parallax, continuity_constraints, prompt, approval_status, notes`.

The Phase B camera/motion guide explicitly defines requested motion vocabulary: `HOLD`, `PUSH_IN`, `PULL_OUT`, `PAN`, `TILT`, `TRACK`, `PARALLAX`, `LAYER_REVEAL`, `MAP_TRAVEL`, `DOCUMENT_REVEAL`, `COUNTER_BUILD`, `LINE_DRAW`, `OBJECT_MOVE`, `CUT`, `MATCH_CUT`.

## 2. Material mismatches corrected in schema/mapping v1.1

### 2.1 Requested motion is not execution mode

The v1.0 mapping sent Phase B `motion_type` to `motion.mode`. That was semantically incorrect.

- Phase B `motion_type` now maps to `motion.intent_type` and is validated against the exact documented Phase B vocabulary.
- `motion.mode` is an optional FASE C resolution, selected only after structured specification and adapter-capability checks.
- `motion.camera_family` is also a FASE C resolution; descriptive `camera_plan` is preserved separately.
- Descriptive animation-plan action text is never converted into executable `element_actions`.

### 2.2 Animation plan fields are preserved as source intent

The bridge output wraps semantic animation fields under `animation_intent` and retains original `source_fields`. Schema v1.1 mirrors that structure in `motion.animation_intents[]`, including the independent animation lifecycle, approval status and source duration.

- `clip_duration_seconds` remains an animation-intent field; it is not automatically copied to resolved `motion.duration_seconds`.
- `static_elements`, camera, parallax and continuity constraints remain constraints/notes, not commands.
- `prompt` is preserved as source context and is not automatically submitted to a generation provider.
- `PRESERVED_NOT_EXECUTED` explicitly distinguishes preservation from execution.

### 2.3 Descriptive composition fields are not normalized layers

- `layer_plan` remains `visual_intent.layer_plan`; it does not automatically become `composition.layers`.
- `camera_plan` remains `visual_intent.camera_plan`; only explicit structured camera specifications can populate normalized camera fields.
- `transition` remains `visual_intent.transition_intent`; structured transition output is separate.
- `onscreen_text` remains exact source intent; `text_overlays` require exact text and an explicit source/authority.
- `asset_ids` map to `composition.asset_refs`; asset presence does not assign layer role, geometry, z-order or alpha.

### 2.4 Unapproved controlled vocabularies

The Phase B CSV declares `visual_function` and `visual_method` fields, but the inspected Phase B workflow and templates do not normatively define their complete allowed value sets. The v1.0 proposed schema contained enums without an authoritative source mapping. Schema v1.1 therefore preserves these as strings and marks their controlled vocabularies unresolved. No values are silently normalized.

### 2.5 Channel identity

The proposed scene schema requires `channel_id` to enforce channel-specific rules, but the inspected Phase B scene-plan CSV does not carry it and the active Vox B→C v1.1.0 scene contract does not require it. The value must be supplied by a versioned package-level extension or other authoritative handoff metadata. It must not be guessed from a visual model name.

## 3. Resolved mapping items in v1.2.0

| Item | Current treatment | Required decision |
|---|---|---|
| `visual_function` vocabulary | Resolved: 12 uppercase tokens from `VISUAL_PLANNING_WORKFLOW.md` | Enforced by adapter and schema v1.2.0 |
| `visual_method` vocabulary | Resolved: nine source categories mapped to stable tokens in `VISUAL_TAXONOMY_v1.0.0.md` | Enforced by adapter and schema v1.2.0 |
| `channel_id` | Resolved: copied from validated `handoff/a_to_b_handoff.json` | Exporter v1.1 validates A→B route, approval state and episode match; copies channel_id/handoff_id into manifest and preserves envelope |
| `spatial_mode` | Nullable; null means unresolved | Phase B must specify or FASE C must block execution until resolved |
| `composition.layers[]` | Requires explicit structured layer records | Define source format for layer role, z-index, position, alpha and asset relation |
| `composition.camera` | Structured only | Define camera spec contract; preserve prose separately |
| `transitions` | Structured only | Define transition object schema and supported values |
| `text_overlays` | Requires exact text and authority | Define source/authority, language and placement fields |
| `motion.element_actions[]` | Structured executable actions only | Define action grammar and engine-neutral state model |
| rights/provenance | Asset Registry metadata and review | No automated legal clearance claim |
| chapter duration bound | Runtime check against measured audio | Design-time validator cannot prove audio bounds |
| alpha status | Must be inspected from actual pixels/mask | Never accept provider/prompt assertions as proof |

## 4. Schema/Exporter v1.2 and v1.1 resolution

The proposed `scene-composition.v1.2.0.schema.json` and `SCENE_COMPOSITION_SCHEMA_v1.2.0.md` close the three vocabulary/provenance gaps. The episode document envelope requires `episode_id`, `channel_id`, `source_handoff_id` and `scenes`; each scene must match the envelope. Channel identity is not guessed from project/model/folder.

The Phase B source package now requires `handoff/a_to_b_handoff.json`. Vox Exporter v1.1 validates it with Core `validate_handoff()`, checks the route and `APPROVED_FOR_PHASE_B` state, matches the episode ID, and copies the channel/handoff IDs into the delivery manifest. The original envelope is included in the output and its hash is recorded in the handoff audit.

The visual taxonomy is explicit and versioned. Unknown function/method/motion values block. Legacy `motion_type=NONE` is treated only as an absence marker, not as a movement value.

## 5. Validator v1.2 behavior

The design-time validator now loads the versioned v1.1 schema and checks the JSON Schema keywords used by that file without adding a third-party runtime dependency. It also enforces cross-scene invariants:

- duplicate scene IDs and duplicate sequence numbers within chapter;
- overlapping scene intervals within the same episode/chapter;
- Global Dossiers five-model episode lock and Flat Vector module restriction;
- safe relative asset paths and unique layer IDs;
- explicit image approval/hash linkage for generated video;
- Global Dossiers generated clip duration no greater than 5 seconds.

It cannot measure actual audio, inspect asset pixels, verify rights, reconcile the active Asset Registry, or establish renderer capability.

## 6. Adoption decision

Schema v1.1.0 and mapping v1.1.0 are **not adopted** as the operational B→C contract. Vox B→C v1.1.0 remains the operational candidate while these gaps are resolved and the new schema is tested against representative scenes and the actual Windows Production System.
