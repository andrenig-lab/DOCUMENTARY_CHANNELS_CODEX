---
name: render-and-qc
description: Executes controlled media renders and verifies audiovisual integrity, timing, technical output and visual acceptance. Use for FASE C preview/final render, mux, inspection and QC reporting.
---

# Render and QC

## Preconditions

- B→C delivery is approved.
- All required assets and composition plans are validated.
- Engine capabilities and target environment are verified.
- Render profile and resource/cost limits are approved.
- Approved narration/audio source hashes are recorded.

## Workflow

1. Record source package hash, repository commit, engine/tool versions and environment.
2. Run preflight and stop on blockers.
3. Probe every audio/video source with FFprobe or equivalent.
4. Verify chapter durations and timeline against actual audio files.
5. Build preview renders first when appropriate.
6. Inspect frame dimensions, FPS, duration, codec, pixel format and expected output tracks.
7. Verify audio stream presence, duration, sample rate/channel layout and approved source integrity.
8. Render final outputs using explicit deterministic settings; record all arguments/configuration.
9. Inspect representative frames and full playback where possible; create contact sheets and QC logs.
10. Check black/frozen frames, missing assets, clipping, text legibility, visual-model consistency, transitions, sync and discontinuities.
11. Compare final audio against approved source. No automatic cut, speed change, stretch, reorder or replacement is permitted.
12. Generate a machine-readable QC report with PASS/FAIL/BLOCKED per check and evidence references.
13. Mark render accepted only after the authorized review/approval is recorded.

## Required report

- episode/package IDs and hashes;
- host OS/hardware and renderer versions;
- input/output paths and hashes;
- render profile and measured properties;
- audio integrity comparison;
- technical QC results;
- visual QC findings with scene IDs/timecodes;
- warnings, blockers and known limitations;
- reviewer/approval state.

## Failure handling

Do not call a render complete if a process exited unsuccessfully, output is missing/empty, media probe fails, audio integrity fails or blockers remain. Preserve logs and partial artifacts for diagnosis.

## Purpose and authority

Own final media inspection and the evidence-based QC report for an explicitly approved render. This Skill verifies the output; it does not approve editorial or visual meaning on behalf of FASE A/B.

## Validation and acceptance

Probe the complete file with FFprobe and verify container, video/audio streams, duration, frame rate, dimensions, aspect ratio, codec and audio properties against the delivery profile. Inspect representative frames and a contact sheet for black/frozen frames, clipped text, missing layers, broken transitions, visual-model drift and continuity. Compare narration/audio integrity against the approved source using the applicable hash and duration checks. Report every failed criterion; a successful encoder exit code alone is not a pass.

## Example and acceptance test

Given a rendered MP4 and its approved source audio, produce a machine-readable QC report containing media probe output, source/output hashes, frame samples, audio comparison result, delivery-profile checks and PASS/FAIL/BLOCKED status. The test passes only when every required check has an evidence reference and a human reviewer can reproduce the conclusion.

## Failure and recovery

Mark BLOCKED for missing source references, unmeasured audio, unreadable output or incomplete inspection. Mark FAIL for a proven technical violation. Preserve the render and logs; do not conceal failed checks, overwrite the only source render or mark the episode approved without the authorized review.
