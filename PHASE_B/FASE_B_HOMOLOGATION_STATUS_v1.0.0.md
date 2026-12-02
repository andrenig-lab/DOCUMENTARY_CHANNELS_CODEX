# FASE B — Homologation Status

**Version:** 1.0.0  
**Date:** 2026-12-01  
**Status:** DOCUMENTATION_AND_STATIC_CONTRACT_AUDIT_PASSED; RUNTIME_AND_PRODUCTION_HOMOLOGATION_PENDING

## 1. What is homologated in this repository

The repository baseline has passed a static consistency audit covering:

- FASE B ownership and boundaries relative to FASE A, FASE C and CORE.
- Separation of Global Dossiers and Fern visual governance.
- Five canonical Global Dossiers model IDs and the internal-only Flat Vector 2D module.
- Presence and exact manual/Composition Atlas references for all five model Skills.
- Fern Skill separation from the Global Dossiers model catalog and preservation of the four functional families in its reference playbook.
- Scene Plan v2 minimum fields and asset-manifest template minimum B→C fields.
- JSON syntax of the proposed scene-composition and extended asset-manifest schemas.
- Markdown formatting guard for accidental literal backslash-n sequences in core project documents.

The automated audit is `scripts/validate_phase_b_homologation.py`. It is executed by GitHub Actions when Phase B, model, Fern, Skill or validator files change.

## 2. Canonical Global Dossiers visual identity

Exactly five episode-level models are allowed:

1. `ARCHIVAL_INVESTIGATION`
2. `CARTOGRAPHIC_EDITORIAL`
3. `PAPER_COLLAGE_DOCUMENTARY`
4. `MIXED_MEDIA_MOTION_GRAPHICS`
5. `CINEMATIC_PAPER_DIORAMA`

`FLAT_VECTOR_2D` remains an internal module of `MIXED_MEDIA_MOTION_GRAPHICS`, never an episode-level sixth model. A Global Dossiers episode locks one model for its duration.

## 3. Fern boundary

Fern does not use the Global Dossiers model registry. Its four documented functional families are documentary material, cinematic material, visual explanation and human material. They are functional families, not four fixed episode-level styles. Direction remains episode-specific and evidence-grounded.

## 4. Contract boundary

The current B→C v1.1.0 importer/preflight remains authoritative for active delivery. The extended asset-manifest specification and engine-neutral scene-composition schema are proposals until versioned migration and integration tests pass. Preservation of extended planning fields does not mean FASE C currently executes them.

## 5. What is not homologated

This repository audit does not prove:

- Codex/Claude Code/Antigravity Skill discovery or invocation.
- Google Flow account access, UI automation, batch generation or provider reliability.
- Image fidelity, factual correctness, segmentation quality, alpha transparency or mask edges.
- Remotion rendering, 2.5D depth, Blender/Three.js true 3D, or engine capability on the production PC.
- Real audio duration alignment, narration/transcript matching, final render, mux, audiovisual quality or episode approval.

These require the target runtime, approved inputs, provider authorization where applicable, and human visual review.

## 6. Acceptance evidence

A passing GitHub Actions run verifies repository-level static checks and automated tests only. Record the run URL/ID and commit SHA in the project handoff when the workflow passes. Do not promote this status to RUNTIME_HOMOLOGATED or PRODUCTION_HOMOLOGATED without the evidence listed above.
