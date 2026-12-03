# WhisperX environment

WhisperX is installed separately from the Core because its speech/ML dependencies are large and evolve independently. The mandatory pre-FASE B gate must transcribe the actual received chapter audio, align the recognized words to those same bytes, compare against the approved FASE A text and preserve the source audio unchanged. It must never align a supplied script as if it were a transcription or rewrite approved audio.

## Mandatory pre-FASE B gate

Execution ownership: the FASE C technical operator runs this preflight before B begins; FASE A retains editorial approval and discrepancy decisions. Running the preflight does not start C rendering.

Use `scripts/run_whisperx_alignment.py run` with an `APPROVED_AUDIO_RECEIVED` manifest that pins the approved script version/hash and every chapter audio path/hash. The runner performs WhisperX transcription on the real audio, word-level alignment on that audio, duration/stream checks with `ffprobe`, transcript comparison, and writes hash-bound artifacts under the episode analysis directory. Model checkpoints may need to be downloaded on first use; this task has not performed real-episode transcription or downloaded ASR weights.

Inspect transcript uncertainty and every script/audio difference. Release only through the runner's `release` command after an explicit human decision. A matching/punctuation-only transcript requires `APPROVE_MATCHED`; substantive differences block until FASE A decides, and `ACCEPT_AUDIO_AS_IS` must point to a new FASE A-approved text/version (`--authorized-reference`, `--authorized-version`, `--reference-approval-ref`) whose words match the audio recognition. The package preserves the superseded script reference and makes the newly approved reference current. `REGENERATE_AUDIO` and `RETURN_TO_PHASE_A` leave the package blocked. Never edit the approved audio or script to force a match.

`python scripts/validate_whisperx_alignment.py --episode-root <episode-root> --package <relative-package-path> --episode-id <episode-id>` verifies the release package against current files and prints `READY_FOR_PHASE_B` only when every required chapter has complete word timestamps and all hashes and approvals match. Both A→B and B→C handoffs revalidate it. B→C transports the exact package and inputs. Flow image-batch initialization and each submission also recheck this package; this gate does not authorize generation. An audio byte change invalidates the old package and requires a fresh run and release.

The existing `scripts/whisperx_alignment_probe.py` is an alignment-only technical probe with supplied text; it is not a production transcript and cannot pass the new gate.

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
