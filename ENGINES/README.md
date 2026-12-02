# Engines

The Python Core remains responsible for orchestration, data, validation, and processing. Engines receive validated inputs and return artifacts; they do not own project state or alter approved narration/audio.

- **Remotion:** deterministic 2D/2.5D motion graphics. The local scaffold and synthetic render are in `REMOTION/`.
- **FFmpeg/FFprobe:** media probing, encoding, muxing, and finalization. The project uses the existing system installation.
- **Blender:** optional, only for a scene that has an approved and explicit 3D requirement. It is not installed or required by the Core.
- **WhisperX:** isolated speech alignment environment; its output is checked against approved narration and audio fingerprints.

Engine capability must be verified before selection. A successful synthetic render is not production homologation.
