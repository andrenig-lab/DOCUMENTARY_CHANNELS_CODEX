# Asset Intelligence Test Report — Task 04

**Date:** 2026-12-02
**Scope:** local Asset Intelligence changes, repository contracts and synthetic FASE B/C integration. No real episode was produced.

## Checks performed

| Check | Result |
|---|---:|
| `python -m unittest discover -s ASSET_INTELLIGENCE -p 'test_*.py' -v` | 23 passed |
| `python -m unittest discover -s tests -v` | 64 passed |
| `python -m unittest discover -s CORE/tests -v` | 172 passed |
| `scripts/validate_agent_skills.py` | 22 skill packages passed |
| `py_compile` for Asset Intelligence runtime and tests | Passed |
| `git diff --check` | Passed after removing trailing whitespace |
| Codex skill sync dry run | 1 update planned, 21 unchanged, no conflicts |

The test suites ran with the repository's local Python environment on Windows. Video tests use synthetic FFmpeg media. PDF tests create synthetic documents. Tests do not establish legal clearance or production homologation.

## Live bounded acquisition

A public Wikimedia Commons result was searched, opened at its source page, downloaded through the existing HTTPS host allowlist, inspected locally and appended to a test-only JSONL inventory. The selected CC0 image is `Blue flower (public domain).jpg`; the recorded file is JPEG, 1536×2048, 615,999 bytes, SHA-256 `2fd182e163cc6e3b680ac7195e679d632f60ebb908bcb16b654885ef78a9a02d`. Both the acquisition and inventory remain `PENDING_REVIEW`; this is not an episode asset approval. Test data is under ignored `.venv` storage and is not part of the repository change.

Openverse anonymous image search was also exercised. Candidate metadata is kept pending; a result whose original host was outside the current download allowlist was not downloaded.

## Explicit limits

- Google Flow was not configured or opened. The age context available to this assistant session is 13–17, while Google requires verified age 18+; this is session-scoped and not a verified project-wide operator identity. No account or credits were accessed. See the separate correction report for the history and per-dimension states.
- OCR recognition was not validated because Tesseract was unavailable. The synthetic test verifies that an OCR attempt and its status are explicitly represented.
- PyMuPDF is optional and AGPL-3.0; this environment installed it only inside ignored `.venv`. Commercial deployment requires a license review or an appropriate commercial license.
- `AGENT_SKILLS/asset-research-and-rights/SKILL.md` passed the dry-run conflict check for Codex sync, but actual sync to `.agents/skills` was denied by the workspace's read-only boundary. Canonical Skill is updated; native discovery copy remains stale until synchronized in an authorized writable environment.
- Flow candidate's own temporary source test suite passed 9/9; that only covers repository tests, not Flow authentication, job execution, or live generation.
