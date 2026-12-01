# Visual Intent Bridge v1.2.0 — Test Report

**Classification:** isolated source-package regression tests and repository patcher tests.  
**No user Windows installation, real episode, render or production QC is claimed.**

## 1. Exact external source tested

- Package: `FASE_C_EXECUTION_CORE_v0.1.0.zip`
- SHA-256: `febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`
- Source extracted to a temporary directory; original ZIP and extracted source tree were not modified.

The bridge transformations were applied to an isolated copy of the exact source files `CORE/visual_interpreter.py`, `CORE/composition_engine.py` and their two corresponding test modules.

## 2. External source regression results

- Visual Interpreter tests after bridge: **9/9 passed**.
- Composition Engine tests after bridge: **10/10 passed**.
- Complete Execution Core source test suite after bridge: **49/49 passed**.

The three new Visual Interpreter tests and two new Composition Engine tests cover:
1. Phase B semantic fields exposed under `visual_intent`, including parsing JSON-encoded lists/objects.
2. Scene-linked `animation_plan` entries exposed under `animation_intents`, while preserving unknown source fields.
3. Unassigned animation rows preserved with a warning rather than silently dropped.
4. Scene-level `visual_intent` and `animation_intents` survive into `composition_manifest.json`.
5. The report-level animation plan, including unassigned entries, survives composition; malformed scene animation data blocks instead of being silently dropped.

The tests assert that a descriptive animation action does not automatically change the existing camera or motion family and that `render_ready` remains false.

## 3. Repository patcher test results

The repository Core CI now includes tests for the patcher's behavior using isolated fixture files:

- default invocation is read-only audit;
- `--apply` creates backups and applies the patch;
- a second `--apply` is idempotent;
- partial/unknown patch states are refused.

Latest Core CI at commit `c9d18c34f110d01e500e32cdf2601c16accce1d5`:
- Core tests: **54 passed** on Ubuntu Python 3.12.
- Core tests: **54 passed** on Windows Python 3.12.
- Wheel build and adapter audit: passed.
- Agent Skills Validation: passed.

CI:
- Core: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46561530765
- Agent Skills: https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46561540763

## 4. What is now preserved

The Visual Interpreter output adds:
- per-scene `visual_intent` for editorial/semantic fields;
- per-scene `animation_intents` linked by `scene_id`;
- report-level `animation_plan.entries` and `unassigned_entries`;
- explicit `PRESERVED_NOT_EXECUTED` status for animation-plan entries.

Original `source_fields` are retained. JSON list/object strings are parsed only in the new semantic view; the original source record remains available.

## 5. Boundaries

This validates the patch against an isolated copy of the supplied Linux-tested source package and validates the patcher's audit/apply/idempotence behavior against fixtures in Windows/Linux CI.

It does **not** prove:
- that the patch has been installed on the user's Windows machine;
- that the user's active Production System has the same source hash;
- that any renderer can execute the preserved intent;
- that animation, image-to-video, 3D, muxing or audiovisual QC works;
- that any real episode has been produced or approved.

The Execution Core source already aggregates per-scene engine requirements into an episode-level union and runs the Asset Registry eligibility gate before composition. Those are orchestrator-level controls; the remaining capability gap is the absence of verified production adapter profiles and project-specific render implementations. Other remaining work includes episode_config validation, structured-spec governance, and actual renderer/assembly/QC implementations.
