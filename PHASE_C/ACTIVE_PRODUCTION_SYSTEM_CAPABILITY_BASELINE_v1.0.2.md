# Active Production System — Capability Baseline v1.0.2

**Source:** supplied `FASE_C_ARCHITECTURE.md`, `IMAGE_ANIMATION_AND_COMPOSITION_ENGINE.md`, `AUDIO_AND_TIMELINE_ENGINE.md`, `RENDER_AND_EXPORT_CONFIGURATION.md` and `VOX_IMPORT_AND_INTEGRATION_STATUS.md`.  
**Purpose:** prevent the future agent from assuming that planned engines already exist in the active Phase C runtime.

## 1. Active execution graph

```text
RUN_EPISODE.ps1
  └─ CORE/execution_core.py
      ├─ delivery_importer.py
      ├─ asset_registry.py
      ├─ timeline_builder.py
      ├─ visual_interpreter.py
      ├─ engine_adapters.py
      ├─ composition_engine.py
      └─ render_engine.py
```

The active renderer creates scene frames with Pillow and uses FFmpeg for encode/concat/mux/QC. The runtime depends on Python standard library, Pillow and external FFmpeg/FFprobe executables.

There is no Remotion/Node dependency in the active runtime. A Remotion adapter profile in configuration is capability metadata, not proof that Remotion is installed or invoked.

## 2. Current composition support

- Explicit composition/visual-spec JSON can describe image, exact text, rectangle, ellipse, line, polygon and polyline primitives.
- Position and style must be declared. The renderer does not infer a multi-asset layout.
- Without machine-readable placement, the first approved image may be used as the plate while other assets are reported as unpositioned.
- Alpha transparency is consumed when an approved alpha clip is overlaid on a plate; this is not a universal background-removal/segmentation engine.
- Basic vector primitives do not imply arbitrary vector keyframes, rigs or a general motion-graphics engine.
- No evidence of a universal mask engine or procedural map/GIS engine.

## 3. Camera and parallax

Documented conservative camera states include:
- `STATIC/HOLD`
- `PUSH_IN`
- `PULL_OUT`
- `PAN_L/R`
- `TRUCK_L/R`

These are limited FFmpeg filter movements. STATIC does not imply a hidden zoom. True 2.5D parallax requires separate depth layers or an approved clip. A flattened PNG must not be converted into fake depth.

## 4. Animation and I2V

The animation plan links by `scene_id` and may select an approved video `asset_id`. The renderer may:
- use a selected video as the scene visual;
- freeze the last frame if the clip is shorter than the scene;
- overlay an alpha clip on a still and return to the still afterward.

Generative animation is limited to five seconds when marked as generative or referenced by the plan. Arbitrary vector-shape keyframes are not executed. Prompt text does not generate animation.

There is no Image-to-Video generation inside FASE C. FASE B or an external provider generates the clip, obtains approval, registers it as an asset with metadata/hash/approval, and C integrates it. There is no automatic Google Flow, ComfyUI, Runway or similar generation call in the active runtime.

## 5. Transitions

Documented support: clean cuts and explicit fades. Wipes, morphs, paper wipes and other unimplemented special transitions are reported. A clean cut may be used only when compatible with approved intent; if a special transition is essential, block and return to FASE B rather than falsifying the result.

## 6. Model-specific execution boundary

No independent specialized renderers currently exist for the five Global Dossiers models. No specialized Map Engine, Image-to-Video Engine, 2D rig system, real parallax engine or independent five-model renderer suite is documented.

The active system is a working Python/Pillow/FFmpeg production core for a bounded subset of the approved handoff. It is not a general NLE, AI visual generator, Remotion project generator or universal 2.5D/3D animation engine.

## 7. Audio and timeline

- Chapter audio is referenced by `delivery_manifest.json`; WAV/MP3 are documented but actual support depends on the installed FFmpeg/FFprobe build.
- FFprobe measures stream and duration.
- Timeline uses chapter-local seconds and calculates global offsets from measured chapter durations.
- Audio sources are not edited. No time-stretch, speed change, trim, shortening, reordering or rewrite.
- Chapters are concatenated in manifest order and muxed; export profile re-encodes final audio to AAC while preserving source files in the workspace.
- Transcript timestamps are supplied by A/B. Runtime validates structure/time but does not perform phonetic forced alignment or certify word-level waveform correspondence.
- Gaps are not filled automatically with generic scenes; overlaps are blocked/diagnosed.

## 8. Render profile and host constraints

Documented default profile:
- MP4 / H.264;
- 1280×720;
- 30 FPS;
- quality 22 (CRF for libx264; equivalent option depends on encoder);
- AAC 320 kbps;
- encoder auto with CPU libx264 fallback.

The supplied NVENC test log reported an API mismatch (required 13.1, available 13.0). That historical test failed; it is not evidence of accelerated encoding. Probe the actual current Windows host and FFmpeg build before selecting NVENC. CPU x264 is the documented fallback.

## 9. QC boundary

Automated QC checks file/streams/resolution/FPS/duration/hash and writes a report. It does not judge subjective quality, image repetition, text clarity, model fidelity or perceived synchronization. Generate frame extracts/contact sheets and perform human visual review.

## 10. Codex implementation rule

Codex must inspect the active source code and preserve working components before introducing Remotion, Blender or another engine. New engines should be additive adapters behind capability gates, not a rewrite that discards the working Pillow/FFmpeg path. First prove one small vertical slice and record host-specific capability evidence.
