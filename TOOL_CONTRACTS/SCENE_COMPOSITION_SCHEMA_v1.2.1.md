# Scene Composition Schema v1.2.1

**Status:** proposed, engine-neutral design-time schema. It is not the active B→C delivery contract.  
**Schema:** `schemas/scene-composition.v1.2.1.schema.json`  
**Supersedes for validation:** v1.2.0 (historical file retained).

## Patch contents

- Corrects the internal `schema_version` constant to `1.2.1`. The v1.2.0 schema title and file ID said 1.2.0 while its constant incorrectly required 1.1.0.
- Adds optional `visual_execution_spec_ref`, a relative reference to `planning/scene_visual_specs.json`.
- The structured visual sidecar is independently validated by `scripts/validate_scene_visual_specs.py` against `schemas/scene-visual-specs.v1.0.0.schema.json`.

## Compatibility boundary

This patch does not replace Vox B→C v1.1.0, Preflight v0.2.2, or the FASE C Execution Core. The sidecar is an additive Phase B planning artifact. Its existence and schema validity do not prove asset eligibility, adapter capability, rendering or final QC.

Run:

```powershell
python scripts/validate_scene_composition.py path\to\scene_compositions.json
python scripts/validate_scene_visual_specs.py path\to\scene_visual_specs.json
python -m unittest discover -s tests -v
```
