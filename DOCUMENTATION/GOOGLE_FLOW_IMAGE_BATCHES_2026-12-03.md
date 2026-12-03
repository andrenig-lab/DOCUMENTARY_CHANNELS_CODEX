# Google Flow MCP image batches — 2026-12-03

## Scope and authority

This is the FASE B implementation note for static image generation through the already selected `GTAI-1/flow-mcp` repository. It does not change the provider, global Codex configuration, five-tool allowlist, contracts A/B/C, the active B→C package, the frozen `andrenig-lab/Documentary_Channels` repository, or the responsibility of the Asset Intelligence/Core layers. FASE A remains owner of editorial truth and immutable approved narration; FASE B owns visual direction, image generation and review; FASE C consumes approved packages and executes animation, assembly, rendering and technical QC.

The existing editorial block `INSERT ALL SCENES` remains the sole user-facing prompt convention: English self-contained scene prompts, blank lines, scene IDs, and the final sequential rename instruction. The code parses that input; it does not send the block as one prompt or rewrite the prompts to fit batches.

## Provider evidence

Inspected installed source at `C:\Users\André\flow-mcp`, commit `770e00181390e6a41393be6a185e49e9987fc9c6` (read-only). `src/core.ts` defines `flow_generate` with a `scenes` array, 1–100 scene objects. Each object accepts `prompt`, `type`, `model`, `variants`, `max_credits`, `retries` and other media-specific options. The handler queues one job for each scene in array order and runs jobs sequentially. Its job views expose IDs, scene stems, prompts, status, credit values and file paths. Thus one MCP call can enqueue 20 individual image jobs, but this is not a single 20-image Flow prompt, nor concurrent generation, nor evidence that Flow parses `INSERT ALL SCENES` natively. The chosen batch cap of 20 is this project's operational policy, lower than the installed provider's code limit of 100.

The request builder sets `type=image`, exactly one `variant`, `download_quality=original`, `retries=0`, the confirmed Nano Banana label and `max_credits=0`. The provider performs its own quote check and skips a scene if its quote exceeds this cap. A zero cap is a guard, not a universal free-use guarantee. Model labels and quote behavior must be confirmed in the live Flow UI/job; unexpected model/mode or positive quote blocks generation.

The installed provider normally downloads outputs as part of the generation job. `flow_download` is a recovery path when a completed job has no unique local image file. The integration uses the five currently authorized tools only: `flow_status`, `flow_generate`, `flow_wait`, `flow_assets`, `flow_download`. Flow Agent, video, I2V, narration, editing and assembly remain out of scope.

## Implementation

`scripts/flow_image_batches.py` parses the canonical block, requires exact scene metadata (`asset_id`, `asset_role`), chunks sequentially at no more than 20, builds native MCP scene arguments, persists an atomic JSON journal, waits using job IDs, maps results by returned `scene-XX` stem or exact prompt, checks each image, copies original bytes, compares SHA-256, uses the actual media format in the final filename, and emits the image CSV. It refuses to guess an association or overwrite a different existing file. A call whose outcome is uncertain is marked `NEEDS_REVIEW`; the same episode journal is not automatically resubmitted. A durable journal is required because the MCP job queue itself is in-memory.

Final names follow `GD_[EPISODE_ID]_[SCENE_ID]_[ASSET_ROLE]_v001.[real extension]`. Asset role comes from the approved visual metadata, never from inference.

`ASSET_INTELLIGENCE/asset_intelligence.py::append_generated_image` appends to the existing sidecar inventory, records prompt/provider/tool/job/model, returned generation time only if supplied, ingestion time, credit report, media metadata and hash, and remains `AI_GENERATED`, `PENDING_REVIEW`, with rights pending. It accepts `episode_id: null`; no fictitious Core episode is created. `ASSET_INTELLIGENCE/core_adapter.py::register_generated_image` requires an existing episode, a file inside its workspace and a matching hash before using the existing Core candidate adapter. Core approval remains pending.

`PHASE_B/VISUAL_PLANNING_V2/animation_manifest.schema.json` is an additive FASE B sidecar, not a replacement for the active B→C `animation_plan.csv`. It separates execution strategy (`HOLD`, `PROCEDURAL_2D`, `PARALLAX_2_5D`, `BLENDER_3D`, `HYBRID`, `IMAGE_TO_VIDEO`) from visual motion intent. I2V prompt compilation only emits an explicitly approved still with a matching SHA-256, caps segment duration at five seconds, and otherwise produces no block. The I2V output is a plan only; this code does not call video generation.

## Persistent journal and workflow

For a future episode: freeze the approved model and asset roles; provide the complete block plus exact scene→asset-role/visual-model metadata; create or reuse the episode journal; process one chunk at a time; record returned job IDs before waiting; wait by those IDs; persist results; download only missing files; inspect, copy, hash, rename, and register; create manifests; then route stills to human FASE B review. A malformed, partial, reordered or ambiguous result is `NEEDS_REVIEW`. Resume may continue already submitted jobs and validated files but must not resubmit uncertain or validated work. An ambiguous download is not automatically repeated. No unbounded polling/retry loop exists.

The Codex Skill performs the MCP calls; Python utilities keep parsing, request construction, validation and journal semantics deterministic. The installed MCP source and actual tool schema are the provider integration reference. A staged test batch does not create episodes or alter A/B/C contracts.

### Real Codex ↔ MCP ↔ journal bridge smoke — 2026-12-03

The staged bridge was exercised end to end with five static test images partitioned as batches `[2, 3]` in `%TEMP%\\FLOW_MCP_BRIDGE_SMOKE_2026-12-03`. The full `INSERT ALL SCENES` input was parsed into a persistent journal; each batch was prepared by the CLI before the Codex caller invoked `flow_generate`; actual MCP envelopes were persisted through `record-submit`/`record-wait`; and each completed batch was finalized before the next batch was prepared. The test used no real episode or Core record. All requests were `type=image`, `variants=1`, `model=Nano Banana 2.1`, `max_credits=0`, `retries=0`, and `download_quality=original`.

Batch 1 jobs were `a69abfc9` (scene 001) and `a46d238b` (scene 002). The first `flow_generate` result could not be serialized by the Codex JavaScript runtime (`TextEncoder` was unavailable), so no result envelope was persisted from that call. The jobs were reconciled from a subsequent read-only `flow_status` response and then polled using `flow_wait` by those exact IDs. The journal records `submission_evidence_source=flow_status_reconciliation`; neither job was resubmitted. Batch 2 was submitted once through `flow_generate` and returned jobs `bf9b0205` (scene 003), `3748b90b` (scene 004) and `13ea57b3` (scene 005). `flow_wait` returned `done` for all three. Every job result reported zero credits; both generation requests used the Nano Banana 2.1 model selected in the Flow composer, and the journal recorded that model.

Each `flow_wait` result included one existing local JPEG path, so the normal provider download was used; `flow_assets` and `flow_download` were not needed. The bridge copied, inspected, hashed and renamed all five images, then appended five `AI_GENERATED` / `PENDING_REVIEW` records with `episode_id=null` to a temporary Asset Intelligence sidecar. No item was approved. Files were 1376×768 JPEGs and were visually inspected. SHA-256 values:

| Scene | Job ID | SHA-256 |
|---|---|---|
| 001 | `a69abfc9` | `d277ea2971a4135e00851d19c15201d173832a00f87f66f44397de692b09dbac` |
| 002 | `a46d238b` | `2153849a42fc999f32347ebf7fdd2735f79a7076cd3d6b91d685a658f2a5b213` |
| 003 | `bf9b0205` | `2592cdeda7e351adf83d9c2f19c008c9c3b93994da229f4d9809abf80146fa82` |
| 004 | `3748b90b` | `5812e42bedfe982896c6a2f010f0645c4ac2da4a9c41e9757b3bf0d865b0ce5b` |
| 005 | `13ea57b3` | `6c239323ea3583ce2db632f0289167d5e2f7abb71e3d3fbea856488b0ed477fb` |

This confirms the real bridge path from Codex MCP tool invocation through journal persistence and local registration, including a safe no-resubmit recovery. The temporary workspace and images are local smoke artifacts, not repository deliverables. The missing-file fallback is covered by a bridge test using the observed `flow_assets` list of `{name, kind}` and `flow_download` response `{dir, files}` shapes; no live fallback download was necessary in this smoke.

## Evidence status

| Check | State | Evidence |
|---|---|---|
| Provider repo/commit and source schema | VERIFIED | Read-only inspection of `src/core.ts`, queue and Flow generation handler at the installed commit above. |
| Multi-scene provider request, max and order | VERIFIED | Source schema accepts `scenes` up to 100; handler creates one sequential job per array member. |
| Native `INSERT ALL SCENES` interpretation by Flow | NOT_TESTED | No such provider behavior is claimed; only this local parser recognizes the convention. |
| Zero-credit quote for every smoke image | VERIFIED | All three smoke jobs returned `credits: 0`; the `max_credits=0` guard was present on each submitted scene. Future jobs still require their own quote/result evidence. |
| Model availability in a specific future episode | PENDING | Confirm in current Flow composer before submitting. |
| Codex MCP caller ↔ persistent Python journal bridge | VERIFIED | Five real images ran through `init → prepare → flow_generate → record-submit → wait-request → flow_wait → record-wait → finalize` over batches `[2,3]`; journal stored real job IDs and the temporary Asset Intelligence sidecar received all five records. First-batch submission evidence was safely reconciled with `flow_status` after response serialization failed; there was no resubmission. |
| Real 3-image smoke batch | VERIFIED | A single `flow_generate` call submitted three image scenes; jobs `1bac5dfb`, `cfcfd394`, `93841f23` all reached `done` and reported 0 credits. Model reported in the composer and requests: Nano Banana 2.1. |
| Smoke output download/inspection/hash/rename | VERIFIED | Originals came from Flow as JPEG; three copies at `%TEMP%\DOCUMENTARY_CHANNELS_FLOW_SMOKE_2026-12-03\images`, Pillow verified 1376×768. SHA-256: `d6a55b87a1fec564aead3556cd7d1aaddd65e7d5a8391422dd23b3c9057d2510`, `4993f7aaaf3eb049686729f9fdf1a1fbe6030810b0052364f288cd75de576775`, `417fdf789d16c545bc58baf926bd730b6e2ec3f7bfa7dfbd67038eaff421ea1a`. |
| Smoke sidecar registration | VERIFIED | Three records in a temporary test inventory; no episode ID; each `AI_GENERATED`, `PENDING_REVIEW`, rights `PENDING`, linked to its Flow job. Test `image_generation_manifest.csv` has corresponding IDs and hashes. |
| I2V/video generation | NOT_TESTED / OUT OF SCOPE | No video tool is called by this implementation. |

## Tests

The focused flow suite and MCP bridge suite, repository suite, Asset Intelligence suite, schema checks, `git diff --check`, and official Codex Skill synchronization are run and reported with this change. Unit tests use local fixtures and are not provider smoke evidence. The five-image smoke above is separate live MCP evidence. Do not use 150 live images as a development test.
