# FASE C — Visual Planning v2 Semantic Intent Bridge

**Status:** patch implemented and validated against the supplied Production System source bundle.

## What changes

The Visual Interpreter now emits a first-class `visual_intent` object for the editorial/semantic fields already defined by Visual Planning v2:

- `visual_function`, `visual_claim`, `evidence_required`, `visual_method`
- `visual_hierarchy`, `hero_elements`, `supporting_elements`, `background_surface`
- `layer_plan`, `motion_rationale`

Values are preserved as structured JSON when supplied as JSON. The bridge does not invent motion, camera, layers, or transitions from descriptive text. Those remain driven by explicit executable visual specifications and engine capability checks.

## Install

Copy `apply_visual_intent_bridge.py` to any convenient location, then run:

```powershell
python .\apply_visual_intent_bridge.py --root "D:\YT CANAL DARK\DOCUMENTARY_CHANNELS\FASE_C_EXECUCAO_TECNICA\PRODUCTION_SYSTEM"
```

The patcher is idempotent and checks both target files before editing. It modifies only:
- `CORE\visual_interpreter.py`
- `TESTS\test_visual_interpreter.py`

Then run:

```powershell
python -m unittest discover -s TESTS -v
```

## Validation evidence

Applied to a temporary copy extracted from the supplied master ZIP:
- Visual Interpreter regression tests: **7/7 passed**
- Full Production System test suite: **50/50 passed**

The original source ZIP was not modified. This validation used the supplied source bundle in a temporary Linux environment; it is not evidence of installation on the user's Windows machine.

## Stage 3 closure boundary

This closes the implementation gap for semantic-intent preservation in the Visual Interpreter. It does not certify an actual episode delivery or an audiovisual render. Those are production acceptance/homologation checks requiring the current approved B→C episode package and execution on the target Windows machine.
