---
name: visual-planning-qc
description: Audits FASE B scene coverage, factual fidelity, model consistency, asset rights, timing, continuity, approval and handoff completeness before B-to-C delivery. Use for visual-plan review and pre-handoff acceptance.
---

# Visual Planning QC

## Purpose

Determine whether the approved visual plan and its assets are complete, coherent, evidence-grounded and ready for B→C handoff. This is not a substitute for FASE C technical render QC.

## Read first

- Root `AGENTS.md`.
- `PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md`.
- `PHASE_B/VISUAL_PLANNING_V2/VISUAL_PLANNING_QC.md` for Global Dossiers.
- Channel-specific visual manual and approved model/direction.
- Scene plan, storyboard, continuity bible, asset manifest, source register, approvals and audio/transcript references.

## Audit dimensions

1. **Coverage and synchronization**
   - Every relevant narration passage is covered by a scene or deliberate HOLD.
   - Exact narration excerpts trace to the transcript.
   - Chapter-local times fit measured chapter audio.
   - No scene crosses a chapter boundary.
   - Global offsets use actual measured chapter durations.
   - No audio alteration is proposed or performed.

2. **Accuracy and evidence**
   - Each visual claim has evidence or is clearly classified as illustrative/conceptual.
   - No fabricated document, interface, seal, statistic or historical image is presented as authentic.
   - Qualifiers and uncertainty remain visible.
   - Rights and license are verified or explicitly blocked/pending.

3. **Identity and composition**
   - Correct channel-specific visual governance.
   - Global Dossiers uses one locked model throughout the episode.
   - Fern direction is episode-specific and does not inherit Global Dossiers model IDs.
   - Composition serves the scene's dominant narrative function.
   - Hierarchy, 16:9 legibility, continuity and variety are adequate.
   - Repeated camera/motion patterns have a narrative justification.

4. **Asset and motion feasibility**
   - Every referenced asset exists or is clearly marked pending.
   - Hashes and source references are recorded.
   - Independent motion has actual separate layers or a mask-extraction plan.
   - Alpha, 2.5D and 3D requirements are not assumed without verification.
   - Image-to-Video requests are blocked until the exact corresponding still is explicitly approved and hash-linked. Procedural 2D, 2.5D and true 3D motion specifications may be authored during planning; they require an approved scene/asset plan and verified FASE C capability, not an I2V base-image approval.
   - Generative clips obey the active channel's duration rule.

5. **Approval and handoff**
   - Approval records identify actor, time, asset/version and decision.
   - Scene and asset IDs are consistent.
   - Required files are present and paths are safe.
   - Extended fields are preserved even if current preflight does not interpret them.
   - Delivery status is not set to approved before explicit review.

## Severity classification

- **BLOCKER:** factual/source error, missing mandatory approval, audio mismatch, rights prohibition, missing required asset, broken timing or required capability unavailable.
- **MAJOR:** scene does not communicate its claim, model/identity drift, important continuity failure, unreadable evidence, unplanned layer dependency or incomplete handoff.
- **MINOR:** local legibility/composition issue that does not invalidate the scene's meaning.
- **NOTE:** improvement opportunity or non-blocking uncertainty.

Every finding must include severity, scene/asset ID, evidence, impact and required correction owner (FASE A, B or C).

## Decision

- Any BLOCKER → NOT READY; return to the owning phase.
- MAJOR issues → NOT READY unless explicitly resolved or formally accepted by the authorized owner.
- MINOR/NOTE → record and proceed only if acceptance policy allows.
- Never auto-approve the episode or assets.

## Output

A versioned visual QC report, coverage matrix, findings list, readiness status and handoff checklist.

## Validation and acceptance

Every reported issue must include scene ID, criterion, severity, evidence/reference, expected state, observed state and a concrete correction owner. Check narrative relevance, factual/evidence accuracy, model/channel consistency, composition hierarchy, legibility, continuity, motion rationale, rights/provenance and narration timing. A plan passes only when no blocking or critical issues remain and all required approvals are present.

## Example and acceptance test

If a map scene displays a border not supported by the cited source or date, report a blocking factual-accuracy defect with the scene ID and source mismatch. The test passes when the report prevents B→C approval until the map is corrected or the claim is formally qualified by FASE A.

## Failure and recovery

Do not approve a plan when required source material is inaccessible, timing cannot be verified, or the selected channel/model governance is unclear. Distinguish missing evidence from a stylistic preference; send factual questions to FASE A and visual-direction corrections to FASE B.
