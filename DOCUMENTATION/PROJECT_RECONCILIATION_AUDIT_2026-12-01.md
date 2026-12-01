# Project Reconciliation Audit — 2026-12-01

## Scope and source authority

Audited the complete first conversation (Texto colado(2).txt), its fragment (Texto colado(1).txt), the second continuation (Texto colado(3).txt), the project charter and the current GitHub PR branch. The first conversation's later user-approved corrections supersede its earlier proposals. The second conversation continues the Phase B Vox laboratory and records the latest synthetic integration work.

## Live GitHub baseline before this reconciliation

- Repository: andrenig-lab/Documentary_Channels.
- PR #5: open, Draft, not merged.
- Branch: architecture/portable-agent-skills.
- Branch head at the start of this audit: 34700a6557f8dc449cb82cf439aeca3de4911dbb.
- The PR must remain open and Draft; no merge was performed.
- Core Tests and Agent Skills Validation passed on the inspected branch head before these reconciliation commits.
- The second conversation's synthetic runtime result is COMPOSITION_PLAN_VALIDATED_NOT_RENDERED. No actual episode render or final MP4 was produced.

## CI after reconciliation

- Current branch head after documentation reconciliation: 3279585eb95007237ae017e0a6cf4dea607a6267. CI evidence below is from the Skill/code validation commit cf500ca386694d5f125ed38ecb3762b534bccd2b; subsequent commits updated only README/audit/coverage documentation.
- PR #5 remains open, Draft and unmerged.
- Core Tests run 46578492564: 74/74 passed on Windows and 74/74 passed on Ubuntu (Python 3.12).
- Agent Skills Validation run 46578492557: 22/22 packages passed metadata validation; package audit reported 0 authoring gaps; reference audit reported 54 references and 0 missing; visual-spec tests passed on Windows and Ubuntu; Phase B homologation audit passed.
- The structured visual-spec result is VALIDATED_NOT_RENDERED. These checks do not prove Codex runtime invocation, local Windows/GPU execution, actual animation/rendering or audiovisual quality.

## Confirmed decisions

1. The early “start from zero” direction was superseded by the later explicit user approval to preserve the central Core and complete the approved modular architecture.
2. One integrated user-facing workflow is required. A central orchestrator may use specialist Skills internally.
3. Exactly five Global Dossiers visual models; Flat Vector 2D is inside Mixed Media Motion Graphics.
4. Fern visual identity is undefined and unapproved.
5. Image-first generation only: Text-to-Image, still approval, then Image-to-Video; no Text-to-Video; maximum five seconds per I2V generation.
6. Approved audio is immutable.
7. No real episode test is available; synthetic fixtures are allowed but must remain labeled synthetic.
8. Codex is the later implementation/operator stage. PR #5 remains Draft and must not be merged without approval.

## Gaps found in the repository

### Critical workflow gaps
- The original orchestrator required technical episode identifiers and did not implement the approved new-episode intake sequence: duration → model → topic suggestions → user topic choice.
- Phase A lacked an explicit topic-discovery workflow that combines Fern-derived narrative patterns with original research and market signals.
- The user-facing single-entry workflow was not sufficiently explicit; A/B/C modules could be interpreted as separate user tasks. This is now corrected in the orchestrator, including explicit output contract, measurable acceptance criteria and a concrete invocation/test procedure.

### Missing source knowledge and contracts
- The Phase A v1.1.0 source package (24 files, 23,017 bytes, SHA-256 0ac6c2423e65d4fbcb1e03277885e85ec1c6df6089311c104e1292dd77a8a943) was not present as a complete source set. The repository now contains the consolidated editorial system and A/B/C contract; the remaining original standards and templates still need restoration.
- The full DOCUMENTARY_INTELLIGENCE source subtree was not represented in the repository; a derived digest, source hash and inventory summary have now been added, but the complete non-transcript analytical corpus is still not mirrored. The original DOCUMENTARY_CHANNELS.zip archive is 123,402,188 bytes, SHA-256 daf56b3338a3137174d9a1418a313e0ef9c9265d73a4930821e14bebb011a4d2. Its DOCUMENTARY_INTELLIGENCE subtree contains 218 files. The full archive and raw transcripts are not duplicated here; a derived digest and source manifest are being added.
- The Fern knowledge-transfer playbook v2 contains 12 files (19,210 bytes, SHA-256 384ab28bb32149bdbd881efff9f89c3dcbe27a9210b7aff49c273fbc216fcd02). The repository initially had 8 of 12 documents; the remaining four (01, 10, README_START_HERE and PACKAGE_INVENTORY) have now been restored, completing the 12-document reference playbook.
- The original Vox B→C Delivery Contract v1.1.0 was present in the source archive but absent as a standalone repository document. It has now been restored under PHASE_B/CONTRACTS. The eight-document editable Vox handoff ZIP remains in the user's Library; its source manifest and extracted process findings are in RESEARCH/REFERENCE_STUDIES.
- The current Global Dossiers model manuals were abbreviated even though full source manuals existed in the original project archive. README also mislabeled the abbreviated files as complete. All five manuals have now been expanded from the full source manuals; comparative prompt/video validation remains.

### Version and status inconsistencies
- Phase B Skill referenced Exporter v1.0.0 while the implemented exporter was v1.1.0.
- CORE/CONTRACT_COMPATIBILITY.md still described the earlier manually assembled synthetic ZIP as the latest probe, although the second conversation later recorded an exporter-generated ZIP tested against the exact Preflight/Execution Core sources.
- Scene Composition Schema references were inconsistent across v1.0.0, v1.2.0 and v1.2.1.
- Some README directory claims did not match the actual branch tree.

## Corrections applied in this reconciliation

- Marked Fern visual identity explicitly NOT DEFINED / NOT APPROVED in root governance and Phase B governance.
- Blocked Fern visual production until a separate identity is defined and approved.
- Made the orchestrator the single user-facing entry point and added the approved new-episode intake sequence, including duration, model choice, topic discovery and system-generated episode IDs.
- Added the Phase A topic-discovery method, using Fern as an editorial reference and public market research as supporting evidence.
- Moved Global Dossiers model selection to episode intake; Phase B validates and applies the lock.
- Added optional Style Key and through-line object mechanisms as reference-derived techniques, not mandatory decorations.
- Made the image-first, I2V-only, five-second rule explicit.
- Updated Phase B references to Vox B→C Exporter v1.1.0.
- Updated the compatibility report to reflect the exporter-generated synthetic integration result.
- Restored the original Vox B→C Delivery Contract v1.1.0 as a standalone source document.
- Added a project charter, Phase A editorial system, Documentary Intelligence digest, channel status/profile, asset intelligence guidance, reference study matrix, detailed Vox/iGeek process findings, seven-video evidence inventory, source manifests and decision ledger.
- Expanded all five Global Dossiers model manuals from their full source versions while preserving the five-model catalog and Flat Vector module boundary.

## Remaining work — not yet complete

1. Restore the seven remaining top-level Phase A source documents as separate readable files. The 13 original templates, general A/B/C contract and three top-level source standards are now restored.
2. Complete the Documentary Intelligence source inventory and validate the digest against all non-transcript analytical documents.
3. Verify the restored 12-document Fern playbook against the original source ZIP; retain its reference-only status.
4. Review the five expanded Global Dossiers model manuals against the original style prompts/videos, verify model-specific prompt coverage and preserve any missing model-specific details; do not reduce model grammars to short generic summaries.
5. Review the restored Vox/iGeek process findings and video inventory against all original source artifacts; validate that every adopted mechanism maps to a Skill or contract. The eight-prompt mapping and seven-video evidence limits are now documented.
6. Reconcile the repository folder tree with the approved architecture and repair all stale links/version references.
7. Add regression tests for the new intake, model lock, Fern block and current exporter references.
8. Re-run CI on the new branch head.
9. Runtime invocation in Codex/other agents remains pending. Real episode rendering and audiovisual QC remain pending until an actual approved episode package exists.

## Acceptance rule

This audit is not a claim that the architecture or production system is complete. Completion requires each remaining item to have a repository artifact, a validated link/dependency, tests where applicable and an explicit status. No real render may be claimed until a real MP4 exists and has been reviewed.
