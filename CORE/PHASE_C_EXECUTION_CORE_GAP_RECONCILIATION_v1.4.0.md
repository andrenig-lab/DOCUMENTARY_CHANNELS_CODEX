# FASE C Execution Core — Source and Patch Compatibility Correction v1.4.0

**Status:** corrective audit; supersedes the inaccurate source-capability statement in v1.3.0.  
**Purpose:** distinguish capabilities in pristine source packages from capabilities added by separate patchers.  
**No local installation or production render is claimed.**

## 1. Exact source packages are distinct

### A. FASE_C_EXECUTION_CORE_v0.1.0.zip

Source archive SHA-256:

`febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3`

Direct inspection of the pristine archive's `CORE/visual_interpreter.py` confirms:
- `visual_specs_dir` is supported;
- per-scene `composition_spec_path` / `visual_spec_path` resolution is supported;
- structured `layers` and `keyframes` are read;
- the original interpreter does **not** contain a first-class `visual_intent` object;
- the original interpreter does **not** contain a structured `text_overlays` array.

The source also contains a Composition Engine and a pre-render composition-plan validator. A successful composition plan is not a render.

### B. DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2

This is a separate source package supplied in the AI GEEK handoff. It is not interchangeable with the standalone Execution Core v0.1.0 archive, even where individual modules are byte-identical.

Direct inspection of its pristine `CORE/visual_interpreter.py` likewise confirms:
- native visual-spec path support, layers and keyframes exist;
- no first-class `visual_intent` object exists;
- no structured `text_overlays` array exists.

Its `render_engine.py` supports a bounded set of layer and onscreen-text operations. That does not establish support for the proposed structured text-overlay schema, arbitrary keyframes, all model-specific compositions or true 2.5D/3D.

Do not conflate the two packages or assume a patch tested on one is installed in the other.

## 2. What the Visual Intent Bridge actually adds

`PHASE_C_EXECUTION/PATCHES/apply_visual_intent_bridge.py` is a separate patcher. Its purpose is to add a first-class `visual_intent` object to the Visual Interpreter output and preserve that object through the Composition Engine manifest.

The bridge is not present in the pristine v0.1.0 archive or the pristine v1.0.2 source package. The source-level test reports describe isolated patched copies; they do not prove the user's installed Windows system has the patch.

The bridge must be applied only to a separately backed-up, hash-verified source tree whose exact file layout and expected anchors pass the patcher's read-only audit. Preserve the original ZIP and original source tree unchanged.

## 3. Structured Visual Specs Runtime Bridge v1.4

`PHASE_C_EXECUTION/PATCHES/apply_structured_visual_specs_bridge.py` explicitly requires Visual Intent Bridge v1.3 markers in its target source. Its own guard checks the required markers and exits with an incompatibility error if they are absent. It also refuses partial patch states.

Therefore:
- v1.4 is **not** a standalone patch for pristine v0.1.0;
- v1.4 is **not** proven compatible with pristine DOCUMENTARY_PRODUCTION_SYSTEM_v1.0.2;
- the intended sequence is: verify source identity → apply/audit Visual Intent Bridge v1.3 on an isolated copy → verify the v1.3 markers → audit/apply structured visual-spec bridge v1.4 → run the complete source test suite;
- the sequence is still a proposed source-copy patch path until run against the exact target installation and recorded with hashes.

The v1.4 runtime bridge is intended to map approved Phase B sidecar specs into the existing native visual-spec loader and preserve structured layers, camera, transitions and exact text metadata. Preserving data is not equivalent to executing it in a renderer.

## 4. Evidence and what it proves

Repository reports record:
- Visual Intent Bridge v1.3 isolated-copy tests and full source-suite tests;
- structured visual-spec v1.4 source-copy tests, including Visual Interpreter, Composition Engine and Execution Core mapping checks;
- repository patcher fixture tests for read-only audit, backup/apply behavior, idempotence and refusal of unknown/partial states.

These reports must be read with their stated boundaries:
- a manually patched isolated source copy is not proof that the patcher itself was applied to the user's installation;
- source-shaped CI fixtures are not the same as the exact target source tree;
- a preserved `visual_intent` or sidecar is not proof that a renderer executes its content;
- a composition manifest is not a rendered MP4.

The reported synthetic endpoint remains `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, with `render_ready=false`.

## 5. Required correction to the v1.3.0 report

The statement in `PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.3.0.md` that the pristine v0.1.0 source package already includes Visual Intent Bridge v1.3 support is incorrect.

Correct statement:
- pristine v0.1.0 already has a native structured visual-spec loader for layers/keyframes and associated scene spec files;
- the first-class `visual_intent` object is added by the separate Visual Intent Bridge patch;
- structured text overlays and the extended execution mapping are added by the subsequent v1.4 patch, which requires the v1.3 patch markers.

This v1.4.0 report supersedes that inaccurate statement.

## 6. Current blockers

1. The exact patch chain has not been proven on the user's active Windows Production System.
2. The active target package/version must be identified by archive and source hashes before patching.
3. A real approved B→C episode package is not available for production homologation.
4. Verified production adapters for the five Global Dossiers models are not complete.
5. Animation execution, render orchestration, assembly, mux and final audiovisual QC remain unverified.

## 7. Safe next action

Do not install or apply these patchers to the user's Windows system yet. First complete the integrated synthetic workflow and repository/source reconciliation requested by the first conversation. Later, in the Codex/Windows stage, inspect the actual installed Production System, record its exact version and hashes, back it up, run each patcher's read-only audit, and apply only a verified compatible patch sequence to a separate copy.
