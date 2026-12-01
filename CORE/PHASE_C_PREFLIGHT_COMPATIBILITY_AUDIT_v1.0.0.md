# FASE C Preflight Compatibility Audit — v1.0.0

**Scope:** source-level compatibility audit for Global Dossiers / Vox B→C against the actual AI GEEK Delivery Preflight v0.2.2 and FASE C Execution Core v0.1.0 source packages.

**Status:** source-package tests executed; repository adapter corrected for one discovered contract mismatch. This is not a real-episode or Windows-host homologation.

## 1. Source artifacts inspected

| Artifact | SHA-256 |
|---|---|
| `AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip` | `cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2` |
| Preflight `CORE/delivery_preflight.py` | `02aa5571ccb781635474e3b03e23279fc0dacc560a36a1e9d39e44a658c97b05` |
| Preflight `CORE/visual_catalog.py` | `18db775eccd036fe1ce4c56529a6171597a148f32c9c939b0da5a5ac9370d333` |
| `FASE_C_EXECUTION_CORE_v0.1.0.zip` | `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3` |

The integrated source bundle `FASE_C_SOURCE_BUNDLE_A_B_C_INTEGRATED_v1.1.0.zip` contains the same eight shared CORE modules as the standalone Execution Core package byte-for-byte. In particular, its `delivery_preflight.py` has the same SHA-256 as the standalone v0.2.2 package.

## 2. Tests executed against the supplied source packages

- Delivery Preflight v0.2.2: **6/6 tests passed**.
- FASE C Execution Core v0.1.0: **44/44 tests passed**.
- Combined source-package test result: **50/50 passed**.

These tests were run against the extracted supplied ZIP source in an isolated Linux container. They do not prove that the same files are installed in the user's Windows directory, nor do they prove a real episode has passed.

## 3. Actual intake sequence and responsibility

The source code establishes this sequence:

1. `delivery_importer.py` accepts the Vox ZIP, checks archive safety, and extracts it to staging.
2. The importer validates project/episode IDs and requires `timestamp_basis = CHAPTER_LOCAL_SECONDS`.
3. The importer invokes `delivery_preflight.py` v0.2.2 on the extracted delivery folder.
4. The original ZIP is preserved and hashed; the extracted delivery is registered separately.
5. `asset_registry.py` checks asset bytes, asset-to-scene links, provenance and approval evidence. For image assets, render eligibility requires approval bound to the exact content hash when the strict policy is active.
6. `timeline_builder.py` measures WAV duration using Python's `wave` module and other supported formats through FFprobe, compares declared and measured durations, checks audio hashes and validates scene/transcript bounds.
7. `visual_interpreter.py` translates only supported structured visual specifications into an engine-neutral plan. Descriptive fields are preserved; prose is not silently converted into camera or animation commands.
8. `engine_adapters.py` evaluates declared capabilities and command availability. A capability profile is not proof that a project-specific engine implementation exists.
9. `composition_engine.py` validates a composition plan. The Execution Core returns `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` with `render_ready = false`.

The inspected Execution Core is therefore a pre-render integration pipeline. It is not evidence of completed animation, final rendering, audio mux, or final audiovisual QC.

## 4. What Preflight v0.2.2 actually validates

It validates:
- required manifest keys and approved delivery state;
- canonical visual identity, including the documented legacy Flat Vector alias migration;
- chapter/audio file presence and positive declared duration;
- optional audio SHA-256 when supplied;
- minimum columns and non-empty rows in scene, asset and transcript CSVs;
- chapter references, unique scene/asset IDs, episode-locked visual model;
- positive numeric scene/transcript intervals;
- asset paths, existence, approval state and optional content hash.

It writes `preflight_report.json` and `normalized_delivery_manifest.json` into the extracted delivery folder. It does not overwrite source audio or image/video asset bytes, but it is not literally a zero-write operation on the delivery directory.

## 5. Preflight limits that later stages must enforce

Preflight v0.2.2 explicitly does not:
- infer or require a timestamp basis;
- compare declared audio duration with measured audio duration;
- verify scene or transcript intervals against measured chapter duration;
- create a timeline;
- verify exact narration-to-transcript or narration-to-waveform correspondence;
- execute a visual interpreter, engine adapter, composition, animation or render.

The later Execution Core stages are responsible for several of these checks. A successful Preflight report alone must never be treated as importer completion, timeline validation, render readiness or production approval.

The preflight requires the asset hash column, but a blank hash is not rejected by the preflight implementation. The later Asset Registry is the stronger content-integrity and render-eligibility gate.

## 6. Synthetic end-to-end run against the actual FASE C source

A new isolated package was built with a real 2-second PCM WAV, one hash-registered synthetic image asset, exact transcript segment, approval records and a chapter-local scene plan. The package ZIP was passed through the actual Execution Core v0.1.0 source extracted from the supplied package.

### Positive path

Observed stages:
- Importer: ZIP safely imported; original package hash preserved.
- Legacy Preflight v0.2.2: `passed`.
- Asset Registry: `VALIDATED`; one asset render-eligible after content-hash-bound approval.
- Timeline Builder: `BUILT`; WAV duration measured as 2.0 seconds by the Python WAV reader.
- Visual Interpreter: `INTERPRETED`.
- Asset eligibility gate: `ASSETS_ELIGIBLE`.
- Engine adapter gate: `COMPATIBLE` using an explicitly test-only adapter profile.
- Composition Engine: `COMPOSITION_PLAN_VALIDATED`.
- Execution Core final state: `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready = false`.

The test-only adapter had no executable commands and declared only the one model capability needed by this minimal fixture. It proves pipeline wiring through composition-plan validation, not a real renderer or engine capability.

### Negative-path checks

1. **Scene exceeds actual audio:** a 3-second scene was paired with a 2-second WAV. Preflight passed with its documented warning that it does not measure audio duration or validate scene bounds against measured audio. The actual Timeline Builder then blocked the package: `Cena SC001 fora dos limites do áudio: 0.000000-3.000000s (áudio 2.000000s)`.
2. **Image approval not bound to bytes:** preflight and import passed, but Asset Registry classified the asset as `PATH_MATCH_ONLY_HASH_NOT_ATTESTED`; the asset eligibility gate returned `BLOCKED_ASSET_ELIGIBILITY`.
3. **Missing timestamp basis:** standalone Preflight v0.2.2 passed because it does not require or infer the basis. The actual FASE C Importer blocked the same package before preflight: `timestamp_basis ausente ou incompatível`.

These are synthetic integration probes against the actual supplied source bundle, not tests with a real episode export. They confirm why the gates must remain separate.

## 7. Repository correction from this audit

The repository adapter `CORE/documentary_core/adapters/vox_bc_v1_1.py` previously treated a missing `timestamp_basis` as a warning. The actual FASE C importer rejects a missing or incompatible basis.

The repository adapter now blocks unless:

```text
timestamp_basis = CHAPTER_LOCAL_SECONDS
```

A regression test was added to `CORE/tests/test_vox_adapter.py`.

## 7. Remaining homologation gates

Still required before calling B→C production-homologated:

1. Generate an actual approved Global Dossiers/Vox delivery ZIP from the current FASE B workflow.
2. Run the exact ZIP through the actual Preflight v0.2.2 and actual importer on the target Windows installation.
3. Confirm the installed source hashes match the inspected source package.
4. Run the timeline against the real chapter audio with the installed FFprobe where required; confirm measured durations and audio hashes.
5. Verify content-bound approvals, asset links, and the actual Visual Planning v2 source-to-normalized CSV cross-check.
6. Run the Visual Interpreter and composition-plan gate with the exact approved scene specifications.
7. Test each required engine capability with representative scene inputs. Do not equate a selected adapter or validated composition plan with a working renderer.
8. Complete actual rendering, mux and technical/human QC only after the rendering and finishing components are present and tested.

No real Vox episode delivery ZIP or target-Windows installation was available in this audit. Fern's visual identity is outside this audit and remains undefined.
