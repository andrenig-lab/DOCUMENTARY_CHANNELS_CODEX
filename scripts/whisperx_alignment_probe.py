"""Run a small, explicit word-alignment probe with WhisperX."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("--transcript", required=True)
    parser.add_argument("--language", default="en")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--output", type=Path, default=Path("alignment-result.json"))
    args = parser.parse_args()

    audio_path = args.audio.resolve(strict=True)
    models_dir = args.models_dir.resolve()
    models_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TORCH_HOME", str(models_dir / "torch"))
    os.environ.setdefault("HF_HOME", str(models_dir / "huggingface"))
    os.environ.setdefault("NLTK_DATA", str(models_dir / "nltk"))

    import numpy as np
    import torch
    import whisperx

    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA was requested, but torch.cuda.is_available() is false")

    audio = whisperx.load_audio(str(audio_path))
    duration = len(audio) / whisperx.audio.SAMPLE_RATE
    model, metadata = whisperx.load_align_model(
        language_code=args.language,
        device=args.device,
        model_dir=str(models_dir / "align"),
    )
    result = whisperx.align(
        [{"start": 0.0, "end": duration, "text": args.transcript}],
        model,
        metadata,
        audio,
        args.device,
        return_char_alignments=False,
    )
    words = result.get("word_segments", [])
    if not words:
        raise SystemExit("WhisperX returned no word-level segments")
    invalid = [
        word
        for word in words
        if not isinstance(word.get("start"), (float, int))
        or not isinstance(word.get("end"), (float, int))
        or word["start"] > word["end"]
        or word["start"] < 0
        or word["end"] > duration + 0.05
    ]
    if invalid:
        raise SystemExit(f"Invalid word timestamps: {invalid}")

    report = {
        "classification": "SYNTHETIC_ALIGNMENT_PROBE_NOT_PRODUCTION",
        "audio_file": str(audio_path),
        "audio_duration_seconds": duration,
        "language": args.language,
        "device": args.device,
        "torch_version": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "word_count": len(words),
        "words": words,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "classification", "audio_duration_seconds", "language", "device",
        "torch_version", "cuda_available", "word_count",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
