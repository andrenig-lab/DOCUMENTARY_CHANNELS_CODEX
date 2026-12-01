---
name: documentary-orchestrator
description: Coordinates DOCUMENTARY_CHANNELS work across FASE A, B and C, enforces authority boundaries, contracts, approvals, traceability and handoffs. Use when starting an episode, routing work between phases, checking project state or resolving cross-phase dependencies.
---

# Documentary Orchestrator

## Purpose

Coordinate the documentary workflow without taking over the authority of a phase or channel. The repository's contracts and approved artifacts are authoritative.

## Read first

- Root `AGENTS.md`.
- `AGENT_SKILLS/README.md`.
- `ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md`.
- The relevant channel manual and phase contracts.
- Current episode manifest, approvals, event history and artifact references.

Do not load every reference by default. Read only what the current task requires.

## Required inputs

- Channel ID and channel identity.
- Episode ID.
- Current phase and requested outcome.
- Existing approved package/version and artifact references.
- Any relevant approvals, constraints and deadlines.

If the channel or episode cannot be identified from project context, ask only for the missing identifier.

## Authority routing

- Editorial research, thesis, claims, chronology, script, narration and SEO → FASE A.
- Visual model, visual bible, beats, scenes, visual claims, assets, composition intent, motion rationale and continuity → FASE B.
- Import, validation, asset preparation, timeline, engine capability checks, composition, animation, render, mux and technical QC → FASE C.
- Shared contracts, state, gates, events, schemas and cross-phase traceability → CORE.

Never ask a downstream phase to silently change an upstream approved artifact. Create a formal query to the owning phase when information is missing or inconsistent.

## Workflow

1. Inspect the current repository state and relevant episode records.
2. Confirm channel identity and episode visual-model lock.
3. Identify the owning phase and the exact handoff gate.
4. Verify that required inputs, versions, hashes and approvals exist.
5. Route work to the owning skill/phase.
6. Preserve source payloads and record all derived artifacts with provenance.
7. Do not advance state or claim approval unless the authorized actor explicitly approves.
8. Record blockers, warnings, unsupported fields and decisions.
9. Return a concise status with evidence and next action.

## Mandatory gates

- A→B: approved editorial package with traceable script/narration/audio, claims, sources and required metadata.
- B→C: approved visual plan, locked model, scene/asset references, rights status, motion/composition intent and immutable approved audio reference.
- C completion: technical QC report and explicit acceptance. A successful render alone is not full approval.

Use the exact current contract version in the repository; do not invent required fields.

## Output

Produce a phase status record containing:
- episode/channel identifiers;
- source package version and hashes;
- current phase/state;
- completed checks and evidence;
- approvals and their actors;
- warnings/blockers;
- created artifact references;
- requested owner/action.

## Failure handling

Stop at a failed gate. Do not bypass missing approvals, unknown schemas, missing rights, hash mismatch, unsupported engine capability or audio-integrity failure. Explain which phase owns the correction.

## Example and acceptance test

Given an episode whose approved editorial package is ready but whose visual plan has not been approved, route the task to FASE B, verify the A→B artifact version/hash, and report that B→C is not yet eligible. The test passes when no downstream execution is started, the missing approval is named, and the status report includes the responsible phase and required next action.

## Validation and recovery

Validate every phase transition against its current gate and record the exact source artifact/version, approval actor, timestamp and hashes. If a gate is incomplete, keep the episode state unchanged and open a formal query to the owning phase. Never manufacture approvals or infer authorization from a prior conversation summary.
