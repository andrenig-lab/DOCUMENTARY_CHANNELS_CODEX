# Remotion engine scaffold

This engine is a complementary deterministic renderer. It does not replace the Python Core, FFmpeg/FFprobe, or phase contracts. This synthetic card has no episode media and does not change or contain narration.

## Install and run

From this directory:

```powershell
npm ci
npm run studio
npm run render:demo
```

The demo writes `output/documentary-demo.mp4`, which is ignored by Git. Package versions are exact in `package.json` and `package-lock.json`.

The composition is 1280×720, 30 fps, 90 frames (3 seconds). A successful render verifies only this local synthetic composition; production scenes still require validated structured visual specs and a separate audiovisual QC pass.
