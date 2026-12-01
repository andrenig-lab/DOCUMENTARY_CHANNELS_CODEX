# Scene Plan v2 — Data Dictionary

**Source:** `SCENE_PLAN_DATA_DICTIONARY.md` supplied in the project handoff  
**Scope:** Global Dossiers / Vox Visual Planning v2 field semantics  
**Status:** Source-derived reference; not a claim that every field is consumed by the current FASE C preflight.

The scene-plan CSV is the editorial/visual record of scenes in FASE B. It must not be reduced to the minimum fields read by the current FASE C preflight.

| Field | Rule |
|---|---|
| `scene_id` | Unique within the episode, e.g. SC001 |
| `chapter_id` | Source audio chapter |
| `sequence` | Increasing order within the episode |
| `timestamp_basis` | Always `CHAPTER_LOCAL_SECONDS` in the current Vox contract |
| `start_time_local` / `end_time_local` | Seconds in the chapter audio |
| `episode_offset_seconds` | Sum of actual durations of preceding chapters |
| `start_time_global` / `end_time_global` | Derived values; never replace local times |
| `narration_text_exact` | Exact approved excerpt, no paraphrase |
| `narration_segment_ids` | IDs of covered transcript segments |
| `visual_function` | Primary function from controlled vocabulary |
| `visual_claim` | Claim/idea supported by the image |
| `evidence_required` | Required evidence and rigor level |
| `visual_method` | Archive, photo, document, map, chart, programmatic, composition, illustration or reconstruction |
| `asset_ids` | References to asset manifest |
| `composition_id` | Selected composition/layout |
| `visual_description` | Concrete, verifiable description |
| `onscreen_text` | Exact text; empty when not required |
| `model_id` | One of the five official Global Dossiers models |
| `continuity_refs` | IDs in continuity register |
| `motion_type` / `motion_rationale` | Optional motion and its justification |
| `camera_plan` | Camera movement/state; HOLD is valid |
| `transition` | Cut, match cut, dissolve, editorial wipe, continuity, etc. |
| `image_approval_status` | PENDING / APPROVED / REJECTED / REVISION_REQUIRED |
| `animation_prompt_status` | BLOCKED_UNTIL_IMAGE_APPROVED / NOT_REQUIRED / READY |
| `research_status` | NOT_STARTED / IN_PROGRESS / VERIFIED / BLOCKED |
| `notes` | Risks, qualifiers and limitations |

## Controlled vocabulary

Use `PHASE_B/VISUAL_PLANNING_V2/VISUAL_TAXONOMY_v1.0.0.md` as the normative token list for `visual_function`, `visual_method` and requested `motion_type`. The CSV must use the canonical uppercase tokens. Unknown values block export; the adapter does not guess or silently normalize them. Legacy `motion_type=NONE` is accepted only as an absence marker for optional motion.

## Validation rules

- `end_time_local > start_time_local`.
- A scene must not cross chapter boundaries.
- Intervals must be within the actual measured duration of the chapter audio.
- `narration_text_exact` must match the approved transcript.
- Unknown values must not be filled by assumption.
- `model_id` is the locked Global Dossiers model and remains constant across the episode.
- Fern must use its own approved scene schema/contract; do not force the Global Dossiers `model_id` enumeration onto Fern without an explicit contract change.

## Compatibility warning

The Core's Visual Planning v2 adapter currently maps only documented equivalents and preserves advanced fields. Preservation does not mean that the current FASE C preflight or renderer executes every field. Consult the current field-mapping CSV and Phase C import/integration audit before claiming support.
