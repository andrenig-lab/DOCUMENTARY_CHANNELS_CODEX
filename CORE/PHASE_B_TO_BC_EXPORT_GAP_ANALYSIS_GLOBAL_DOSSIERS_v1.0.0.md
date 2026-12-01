# Global Dossiers Phase B → B-C Export Gap Analysis — v1.0.0

**Scope:** map the supplied Global Dossiers AI Water/Electricity Phase B planning package to the current Visual Planning v2.0.0 and Vox B→C v1.1.0 candidate contracts.

**Status:** analysis only. No source package was rewritten, no approval was created, and no B→C delivery ZIP was emitted.

## 1. Inputs inspected

- `GLOBAL_DOSSIERS_AI_WATER_ELECTRICITY_PHASE_B_PRODUCTION_READY.zip`
- `GD-2026-11-30-AI-WATER-ENERGY_PHASE_A_V2.1_AUDIO_SPLIT.zip`
- Repository adapter: `CORE/documentary_core/adapters/visual_planning_v2.py`
- Repository importer/validator: `CORE/documentary_core/adapters/vox_bc_v1_1.py`
- Actual FASE C Importer and Execution Core source packages documented in `CORE/PHASE_C_PREFLIGHT_COMPATIBILITY_AUDIT_v1.0.0.md`

## 2. Phase B source package inventory

The Phase B ZIP contains:
- `VISUAL_BEAT_PLAN_100_SEMANTIC_V4_1_CONTIGUOUS.csv` — 100 beat rows, including `beat_id`, `source_scene_id`, global timecodes, narration excerpts, visual decisions, image approval fields and Python/Remotion motion descriptions.
- `ANIMATION_PLAN_100_BEATS.csv` — 100 beat rows with `shot_start`, `shot_end`, `narration`, `asset_or_build`, and free-text `python_remotion_action`.
- `CHAPTER_BOUNDARIES_WORD_ALIGNED.csv` — six chapter offsets and durations.
- `WHISPERX_WORD_TIMESTAMPS.csv` — 1,431 word-level timing rows.
- `ASSET_MANIFEST_SHA256.csv` — 14 image files with SHA-256 and intake status.
- `FLOW_ASSET_REGISTER_BATCH_01_AUDIT.csv`, source registers, claim ledger, and supporting plans.

It does not contain a root B→C delivery manifest, canonical B→C scene/asset/transcript CSVs, or chapter audio files.

## 3. Required Visual Planning v2.0.0 fields

The current adapter requires each v2 scene row to include:

- `scene_id`
- `chapter_id`
- `sequence`
- `timestamp_basis`
- `start_time_local`
- `end_time_local`
- `narration_text_exact`
- `visual_function`
- `model_id`
- `image_approval_status`

The supplied beat-plan CSVs use different field names and semantics. For example, the 100-beat plan has `beat_id` and `source_scene_id`, not the required `scene_id`; its timing is expressed as timecodes, not the required chapter-local numeric seconds; and its model and approval fields are named differently.

A conversion is possible only after a deliberate mapping decision establishes whether each beat becomes a B→C scene, how the original source-scene grouping is retained, and how every row is assigned a unique scene ID and sequence. This mapping must not be guessed from column names.

## 4. Timing and narration gates

- The Phase B package contains global timecodes and word-level WhisperX timestamps.
- The current Phase A V2.1 package states `audio_status = NOT_LOCKED` and `timestamp_status = NOT_AVAILABLE_PENDING_FINAL_AUDIO`.
- The Phase A package contains four text parts, not recorded chapter WAVs.
- The beat narration is close to, but not text-identical with, the current Phase A narration. Examples include British/American spelling, number formatting, omitted “percent” tokens and “modelled data centre” versus “model data center”.

Therefore, no existing timestamp can be promoted to final chapter-local timing until the final approved narration and actual chapter WAV files are supplied and measured. The exporter must use measured audio duration, exact transcript excerpts and a declared `CHAPTER_LOCAL_SECONDS` basis. It must not derive final timestamps from word counts or estimated runtime.

## 5. Asset mapping and reuse

The Phase B package uses the same image asset across multiple source scenes. A one-row-per-asset manifest can retain one primary `scene_id`, but all additional scene relationships must be explicit in `planning/asset_scene_links.csv`.

The repository adapter was updated to load and validate that explicit link table. A Phase B source template now exists at `PHASE_B/VISUAL_PLANNING_V2/asset_scene_links_template.v1.1.0.csv`; the populated table is exported as `planning/asset_scene_links.csv`. Regression tests now cover:
- shared asset across scenes rejected when the additional link is absent;
- shared asset across scenes accepted when the explicit link is present.
A separate synthetic run through the actual supplied FASE C Execution Core used two scenes sharing one image and an explicit link row. The actual Asset Registry returned `VALIDATED`, and the asset eligibility gate returned `ASSETS_ELIGIBLE`. This confirms the link-file convention against the real pre-render runtime, not only the repository adapter.

The 14 image SHA-256 values prove file integrity at intake; they do not prove user approval. The Phase B audit labels assets as visual approval candidates or conditional visual approvals. Render eligibility requires a final approval record bound to the exact delivered bytes, not merely a received-file hash.

## 6. Visual instructions versus executable specifications

The current Phase B package contains useful motion-design descriptions such as `python_remotion_action`, `motion_plan_python_remotion`, `animation_mode` and `visual_thesis`. These are planning instructions, not structured engine commands.

The current FASE C Visual Interpreter consumes structured scene and visual-specification data. It does not turn arbitrary prose into verified layers, keyframes, camera parameters or executable animation. A future exporter must preserve the descriptive fields and either:
- include an explicit structured visual-spec JSON for each composition; or
- mark the scene as requiring a separately authored/executed visual specification.

It must not silently reinterpret prose as a completed animation plan.

## 7. Phase B approval-template compatibility correction

The template audit found three field mismatches with the actual FASE C consumers:

- The approval-log template previously used `reviewed_at` and `revision`, while the importer requires `approved_at_utc` and `version`.
- The image-approval template did not include `approved_sha256`, so the Asset Registry could not prove that approval referred to the exact delivered bytes.
- The source-register template did not include the required `source_reference` and `license_status` fields.

The templates were corrected while retaining the historical fields where useful:
- approval log now includes `version` and `approved_at_utc`;
- image approvals now include `approved_sha256`;
- source register now includes `source_reference` and `license_status`.

The Phase B static homologation audit now checks these exact headers. The Vox workflow also documents that a file hash is not approval: the approval-time hash must match the delivered asset bytes.

## 8. Required B→C export package

A production export should contain, at minimum:

- root `delivery_manifest.json` with episode identity, locked visual model, `CHAPTER_LOCAL_SECONDS`, measured chapter audio paths/durations/hashes and canonical CSV paths;
- normalized `planning/scene_plan.csv`;
- preserved source `planning/scene_plan_v2.csv`;
- normalized `planning/asset_manifest.csv`;
- `planning/asset_scene_links.csv` for multi-scene asset reuse;
- `planning/transcript_timestamps.csv` generated from the final approved audio alignment;
- approval records, including content-bound image approvals;
- verified source/provenance register;
- delivered asset bytes and any structured `visual_specs/`;
- preserved source planning package and a handoff index with artifact hashes.

The export must be deterministic, non-destructive and fail closed. It must never fabricate audio, approve assets, invent exact narration text, convert missing visual decisions into executable commands, or mark an unapproved delivery as approved.

## 9. Runtime source-sidecar compatibility

A direct inspection of the supplied FASE C Execution Core v0.1.0 source established additional paths consumed after ZIP import:

- `vox_source/plans/scene_plan.csv`;
- `vox_source/plans/asset_manifest.csv`;
- `vox_source/approvals/image_approvals.csv`;
- `vox_source/research/source_register.csv`;
- `vox_source/inputs/transcript_timestamps.csv`;
- optional `vox_source/plans/animation_plan.csv`;
- optional structured specs under `vox_source/plans/visual_specs/` or `vox_source/visual_specs/`.

The exporter now preserves the Phase B source files at these exact runtime paths. It also requires `source_id` and `provenance` in the Phase B asset manifest, and verifies that every asset's `source_id` resolves in the source register. The asset template was updated accordingly.

The normalized delivery still uses the canonical B→C paths under `planning/`; source-sidecar paths are separate and retained for the FASE C timeline, Asset Registry and Visual Interpreter. This is important: a normalized manifest alone is not the complete input expected by the actual Execution Core.

## 10. Synthetic FASE C runtime integration and compatibility corrections

The supplied Preflight v0.2.2 and Execution Core v0.1.0 source archives were materialized and their original test suites rerun: Preflight **6/6**, Execution Core **44/44**. The eight shared runtime modules in the integrated A/B/C bundle were byte-identical to the standalone Execution Core source; the bundled Preflight module was byte-identical to the standalone v0.2.2 source.

The Visual Planning v2 adapter now preserves `narration_segment_ids` and additionally emits the exact `narration_ref` field consumed by the actual FASE C Timeline Builder. Regression assertions confirm the mapping; the runtime output confirmed `explicit_narration_ref` rather than time-overlap fallback.

A synthetic ZIP generated by `vox_bc_export.py` itself was downloaded from the Linux and Windows CI jobs and run through the exact supplied Preflight and Execution Core source packages. Both platform artifacts were byte-identical (SHA-256 `fb122d9c4b19151ee6319f0278122bc85dbb53a4d67495dbac5420cf657b928c`). The ZIP passed standalone Preflight, actual Importer, Asset Registry, Timeline Builder, Visual Interpreter, asset eligibility, a test-only capability adapter and Composition Engine. Final status: `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, with `render_ready=false`.

This integration exposed two packaging defects which were corrected:
- A silent WAV compressed at 516.5:1 and exceeded the Importer's 500:1 ZIP safety limit. The exporter now stores media and unknown/binary files verbatim and compresses only known text formats.
- Windows JSON sidecars had CRLF line endings while Linux used LF. Explicit LF writes now produce byte-identical cross-platform ZIPs.

The exact source hashes, stage results and reusable harness are recorded in `CORE/FASE_C_RUNTIME_SYNTHETIC_PROBE_v1.0.0.md`. This remains synthetic pre-render validation; it is not a real episode or render homologation.

### Visual Intent Bridge boundary

The supplied Execution Core v0.1.0 `visual_interpreter.py` source does not emit a first-class `visual_intent` object. The separate patch `PHASE_C_EXECUTION/PATCHES/VISUAL_INTENT_BRIDGE.md` and its patcher were validated against the supplied Production System source bundle, but that does not prove the patch is present in the exact Execution Core ZIP or installed on the user's Windows machine. The active runtime target must be reconciled before claiming semantic-intent integration is complete. The bridge must preserve editorial intent as data and must not convert descriptive prose into executable camera/motion commands.

## 11. Remaining integration work

The **FASE B → Vox B-C Export Adapter v1.0.0** is implemented and its synthetic ZIP has passed the actual supplied Preflight v0.2.2 and Execution Core v0.1.0 through composition-plan validation. Core CI passes on Windows and Ubuntu, including wheel packaging and Skills validation. The PR remains open and Draft.

Remaining work:
1. Reconcile the Visual Intent Bridge patch with the exact active FASE C Production System/Execution Core runtime and verify first-class semantic intent on that target.
2. Test structured visual-spec JSON and animation-plan preservation through the actual Visual Interpreter; keep descriptive planning prose separate from executable commands.
3. Decide whether non-WAV chapter audio support is required; exporter v1.0.0 deliberately blocks non-WAV audio.
4. Homologate on the user's target Windows installation when the active FASE C runtime is ready.
5. Run the first real episode only after Phase A editorial approval, final chapter WAVs, final transcript alignment, final scene timing, approved assets with content-bound hashes and the explicit handoff gate exist.

No real episode package was generated. No production approval was created. No renderer or final audiovisual QC was exercised.
