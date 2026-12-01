# Vox B→C Exporter — Structured Visual Sidecar Addendum v1.0.0

**Applies to:** Vox B→C Exporter v1.1.0 candidate.  
**Status:** compatibility clarification; no active delivery-contract change.

## Preservation behavior

The exporter preserves the full Phase B `planning/` tree under:

`vox_source/phase_b_planning/planning/`

When supplied by Phase B, `planning/scene_visual_specs.json` therefore remains available as an immutable source artifact inside the delivery ZIP and is covered by the preserved source package/handoff inventory.

## Important non-consumption boundary

The current exporter does **not** normalize this sidecar into the Execution Core's optional runtime visual-spec directories. The supplied Execution Core v0.1.0 documents optional structured specs under `vox_source/plans/visual_specs/` or `vox_source/visual_specs/`; the preserved Phase B source tree is not automatically discovered as executable specs.

Therefore:
- sidecar preservation is not runtime integration;
- schema validation is not FASE C adapter validation;
- no visual spec is automatically promoted to executable keyframes or render commands;
- the active Vox B→C v1.1.0 package remains unchanged;
- `render_ready` remains false until a dedicated mapping adapter and exact-source runtime tests prove otherwise.

## Next integration requirement

A later FASE C adapter must:
1. load the preserved sidecar by its explicit path;
2. validate episode/channel/handoff provenance and exact scene/chapter/time/asset matches;
3. map only supported fields into the exact Execution Core visual-spec contract;
4. reject unsupported projection, transform, mask, text or transition semantics;
5. preserve original source values and emit a mapping report;
6. run the actual Visual Interpreter and Composition Engine tests on the exact source version;
7. leave render readiness false until a real renderer adapter proves capability.

No local Windows installation, renderer execution, mux, real episode or final audiovisual QC is claimed.
