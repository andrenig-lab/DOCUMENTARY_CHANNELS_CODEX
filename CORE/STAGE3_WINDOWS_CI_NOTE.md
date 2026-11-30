# Stage 3 platform verification note

The Windows runner in the Python 3.12 CI matrix checks the core package's OS portability. It does not certify external media engines, codecs, GPU acceleration, or user-machine configuration. Those require separate Windows integration tests in Stage 3 and final homologation.