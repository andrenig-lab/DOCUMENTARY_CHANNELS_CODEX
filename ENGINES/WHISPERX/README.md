# WhisperX environment

WhisperX is installed separately from the Core because its speech/ML dependencies are large and evolve independently. It is for word-level alignment of approved narration and transcript; it must never rewrite approved audio or substitute a new transcript without an explicit upstream approval.

The CPU environment and exact package lock are recorded here after installation. Model files and Hugging Face caches stay under the ignored `models/` directory. Begin with CPU; CUDA availability and actual GPU alignment are reported separately.

## Planned commands

```powershell
$python312 = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
& $python312 -m venv .venv-whisperx
& .\.venv-whisperx\Scripts\python.exe -m pip install -r ENGINES\WHISPERX\requirements-cpu.lock.txt
```

For a CPU alignment probe, first create a 16 kHz mono PCM WAV with a known approved transcript, then run `scripts/whisperx_alignment_probe.py --device cpu`. The script validates word-level timestamps and writes a JSON report. A synthetic probe is not evidence of production transcript quality.

## GTX 970 GPU compatibility

The GTX 970 is Maxwell compute capability 5.2. The tested PyTorch 2.8.0+cu126 wheel reported CUDA but failed execution with `no kernel image is available`; CUDA availability alone was not sufficient. An isolated compatibility environment was successful with PyTorch 2.5.1+cu121 and WhisperX 3.4.5. The exact resolved environment is in `requirements-gpu-maxwell.lock.txt`; it is separate from the CPU environment.

Create the GPU environment from the pinned lock:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv-whisperx-gpu
& .\.venv-whisperx-gpu\Scripts\python.exe -m pip install -r ENGINES\WHISPERX\requirements-gpu-maxwell.lock.txt
& .\.venv-whisperx-gpu\Scripts\python.exe scripts\whisperx_alignment_probe.py ENGINES\WHISPERX\output\alignment-demo.wav --transcript "The archive records the final journey." --device cuda --models-dir ENGINES\WHISPERX\models --output ENGINES\WHISPERX\output\alignment-result-cuda.json
```

The CUDA alignment probe passed for six words on the supplied 2.40375-second synthetic sample. This confirms a small inference path only; it does not establish production speed, diarization quality, long-form stability, or full-model VRAM capacity. PyTorch 2.5.1 / WhisperX 3.4.5 are an older compatibility stack and should remain isolated from the CPU baseline.

The local machine uses a project-specific Python 3.12.10 installation because the project/WhisperX compatibility window excludes Python 3.14. See `DOCUMENTATION/ENVIRONMENT_STATE_2026-12-02.md` for the exact executable path and limitations.
