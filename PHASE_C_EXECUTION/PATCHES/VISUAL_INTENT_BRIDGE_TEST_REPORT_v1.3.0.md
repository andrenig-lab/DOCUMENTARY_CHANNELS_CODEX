# Visual Intent Bridge v1.3.0 — Test Report

**Classification:** isolated source-package regression tests plus repository patcher fixture CI.  
**No user Windows installation, real episode, renderer, final render or production QC is claimed.**

## 1. Exact external source

- Package: `FASE_C_EXECUTION_CORE_v0.1.0.zip`
- SHA-256: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`
- The archive was copied/extracted to a separate temporary working directory. The original ZIP and extracted source tree were not modified.

The v1.3 bridge transformations were applied to the isolated source copy. They include the v1.2 semantic/animation pass-through plus:
- preservation of Phase B `motion_type` as a separate exact `motion_intent_type`;
- pass-through of requested motion into the composition manifest's `motion.intent_type`;
- preservation of `transition`, `onscreen_text`, `continuity_refs` and `research_status` under `visual_intent`.

## 2. External source regression results

- Visual Interpreter tests: **10/10 passed**.
- Composition Engine tests: **11/11 passed**.
- Full Execution Core source test suite: **51/51 passed**.

New regression cases establish:
1. Additional Phase B visual fields survive as semantic intent.
2. Phase B `DOCUMENT_REVEAL` survives exactly as `motion_intent_type`, even though the legacy normalized family falls back to `CUSTOM`.
3. Assigned and unassigned animation-plan entries remain preserved and explicitly `PRESERVED_NOT_EXECUTED`.
4. Visual intent, animation intent and report-level animation plan survive into `composition_manifest.json`.
5. Requested Phase B motion is copied into `composition_manifest.json` as `motion.intent_type`.
6. Invalid animation-intent container types block composition rather than being silently dropped.

The tests keep `render_ready=false`. No keyframes or executable element actions are generated from descriptive text.

## 3. Repository patcher validation

The repository patcher fixture suite exercises:
- read-only audit by default;
- explicit `--apply`;
- backups for all four target files;
- idempotent re-application;
- refusal of partial/unknown patch states;
- inclusion of requested-motion preservation and composition passthrough tests.

CI at the latest patcher commit is recorded in the PR/Actions history. This fixture CI validates the patcher's behavior against controlled source-shaped fixtures; the external source suite above validates the bridge transformations against the supplied package source.

Repository CI at commit `c0ab6c631e1633bed1715b0fdf59ddb701786021`:
- Core tests passed on Ubuntu and Windows Python 3.12: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46563625029
- Agent Skills Validation passed: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46563633365

## 4. What remains unchanged

- The original FASE C ZIP and extracted source tree remain unchanged.
- No patch has been installed on the user's Windows Production System.
- No real episode or production package has been used.
- No renderer, animation provider, compositor, muxer or audiovisual QC has been executed.
- `render_ready` remains false.

## 5. Interpretation

This validates semantic continuity through Visual Interpreter and Composition Engine on an isolated copy of the supplied source. It does not prove that the declared engine capabilities correspond to working production implementations, or that any of the five Global Dossiers visual models can be rendered by a production adapter.
