# Environment state — 2026-12-02

Machine state captured for `D:\YOUTUBE_CHANNELS\DOCUMENTARY_CHANNELS_CODEX`. This file distinguishes detected installations from tests actually run.

## Git and repository

- Worktree: `D:\YOUTUBE_CHANNELS\DOCUMENTARY_CHANNELS_CODEX`
- Remote: `https://github.com/andrenig-lab/DOCUMENTARY_CHANNELS_CODEX.git`
- Branch: `main`
- Synchronization: `git pull --ff-only origin main` completed; already up to date.
- Architecture reference: `d90c89d876afb633ace7652196b5b275e5ff8e26`, equal to `origin/architecture/portable-agent-skills` at inspection.
- The separate `andrenig-lab/Documentary_Channels` repository was not written to. PR #5 was not merged.

## Python

- Existing global interpreter retained: `C:\Python314\python.exe`, Python 3.14.4.
- Project compatibility environment: `C:\Users\André\AppData\Local\Programs\Python\Python312\python.exe`, Python 3.12.10; installed per-user, no PATH change, no launcher registration.
- Project virtual environment: `.venv`, Python 3.12.10; contains editable `documentary-channels-core` 0.1.0.
- Python 3.12.10 is the last 3.12 release with an official Windows installer. Later 3.12 security releases are source-only. Treat this runtime as a compatibility/test install and reassess the supported patch-level distribution before production deployment.
- Core runtime declares Python `>=3.11` and has no runtime dependencies.
- WhisperX is installed in isolated Python 3.12 environments: CPU under `.venv-whisperx` with WhisperX 3.8.6 and PyTorch 2.8.0+cpu; GTX 970 CUDA compatibility under `.venv-whisperx-gpu` with WhisperX 3.4.5 and PyTorch 2.5.1+cu121. Exact locks and limits are documented in `ENGINES/WHISPERX/`.

## Media and JavaScript tools detected

- FFmpeg and FFprobe: 9.0.2, from `C:\Users\André\AppData\Local\Microsoft\WinGet\Links\`.
- Node.js: 24.15.0; npm 11.12.1; pnpm 11.25.0.
- Remotion packages selected: 4.0.548; React/React DOM 19.3.1. The local render result is recorded in the project setup report.
- GPU from the supplied inventory: NVIDIA GTX 970, 4 GB; driver 582.78; driver-reported CUDA 13.0. A driver CUDA version does not prove that a given PyTorch wheel or GPU architecture is supported.
- Blender was not detected and is not required for current 2D/2.5D work; no installation was made.

## Reproduction and data placement

- Core environment: `C:\Users\André\AppData\Local\Programs\Python\Python312\python.exe -m venv .venv`, then `.\.venv\Scripts\python.exe -m pip install -e .\CORE`.
- Remotion dependencies: from `ENGINES\REMOTION`, run `npm ci`; studio: `npm run studio`; demo: `npm run render:demo`.
- WhisperX CPU and GTX 970 GPU commands are in `ENGINES/WHISPERX/README.md`. The source environments and model caches are project-local and ignored by Git.
- `.venv*`, `node_modules`, model caches, test ZIPs, and rendered outputs are excluded from Git. Use project/local cache directories outside tracked source for model files and media.
- Do not store credentials, tokens, cookies, or large media/model artifacts in Git.

## Validation performed

- Core unittest suite: 172 tests passed on Python 3.14.4 and Python 3.12.10.
- Root Skills/schema/contract suite: 64 tests passed on Python 3.14.4 and Python 3.12.10.
- Asset Intelligence suite: 16 tests passed on Python 3.12.10 with the Core installed editable.
- FFmpeg 9.0.2 created a one-second H.264/AAC MP4; FFprobe confirmed video/audio streams and duration.
- WhisperX CPU 3.8.6 aligned six words from a 2.40375-second synthetic speech sample; all word timestamps passed validation.
- WhisperX 3.4.5 / PyTorch 2.5.1+cu121 aligned the same six words on the GTX 970 (compute capability 5.2, CUDA runtime 12.1). The PyTorch 2.8.0+cu126 wheel detected CUDA but failed execution because the binary lacked a compatible kernel image; this is why the GPU environment uses a separate older pinned stack.
- Remotion 4.0.548 rendered a 90-frame 1280×720 H.264 demo. `npm audit` reported zero vulnerabilities after pinning `ws` 8.23.0.
- Synthetic checks confirm tool paths only. They do not establish production transcription quality, long-form GPU performance, or an approved episode render.
