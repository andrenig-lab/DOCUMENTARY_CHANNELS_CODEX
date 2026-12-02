# Portable Skill Handoff Contract

**Version:** 1.0.0  
**Status:** Proposed shared Skill-to-Skill envelope  
**Schema:** `TOOL_CONTRACTS/schemas/skill-handoff.schema.json`  
**Validator:** `scripts/validate_skill_handoff.py`

## Purpose and boundary

This envelope standardizes the context passed between portable Skills. It does not replace the normative editorial A→B v1.1.0 contract, the Vox B→C v1.1.0 delivery contract, Core entity schemas, or provider tool request/result contracts. It is an orchestration envelope around references to those authoritative artifacts.

The envelope is additive. It preserves extension fields and source artifacts; it must not force a guessed internal schema onto the editorial package or silently flatten richer Visual Planning data.

## Required handoff data

- Stable handoff, episode and channel identifiers.
- Source and destination Skill identifiers and owning phase.
- Requested outcome.
- Source artifact references with path, version and SHA-256 when available.
- Applicable schema/contract references.
- Approval state and approver reference.
- Unresolved questions, risks and constraints.
- Requested output artifact and destination.
- Measurable acceptance criteria.

Optional metadata may carry channel-specific visual model, module, timing basis, asset/scene mapping, immutable-media declarations or future extensions. Unknown metadata must be preserved.

## Gate semantics

- `READY`: all prerequisites and required approvals exist; no unresolved questions remain.
- `BLOCKED`: a prerequisite, approval, asset, evidence item or capability prevents progress.
- `QUERY_REQUIRED`: the owning phase must answer an explicit unresolved question.
- A blocked or query-required handoff cannot advance downstream state.
- FASE A → FASE B requires `APPROVED_FOR_PHASE_B`.
- FASE B → FASE C requires `APPROVED_FOR_PHASE_C`.
- FASE C may inspect and execute approved intent but cannot modify approved narration/audio.
- An adapter may validate the envelope, but the authoritative phase importer/preflight remains responsible for its own package.

## Channel governance

### Global Dossiers

The episode uses exactly one of the five canonical models: `ARCHIVAL_INVESTIGATION`, `CARTOGRAPHIC_EDITORIAL`, `PAPER_COLLAGE_DOCUMENTARY`, `MIXED_MEDIA_MOTION_GRAPHICS`, or `CINEMATIC_PAPER_DIORAMA`. `FLAT_VECTOR_2D` is only a module inside `MIXED_MEDIA_MOTION_GRAPHICS`.

### Fern

Fern is a separate channel. This contract does not assign it a visual identity or a Global Dossiers model. A Fern handoff may explicitly state that visual direction is not yet defined; the channel's visual direction remains subject to its own future approval.

## Validation

Run:

```bash
python scripts/validate_skill_handoff.py path/to/handoff.json
python -m unittest tests.test_skill_handoff_validator -v
```

The tests are contract-level simulations using synthetic payloads. They validate gate logic and channel boundaries only. They do not invoke Codex/other agents, call Google Flow, inspect real media, import a real A→B/B→C delivery ZIP, render a video, or establish production homologation.

## Failure behavior

Reject malformed required fields, invalid artifact hashes, unauthorized phase transitions, channel/model conflicts and attempts to mutate approved narration. Preserve source payloads. Return a blocked/query-required result rather than fabricating missing approvals or advancing state.
