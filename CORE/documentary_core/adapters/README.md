# Contract adapters

Adapters preserve the original source package and translate a specific, versioned handoff into canonical core records. They must not silently discard unknown fields or claim a downstream capability that has not been implemented.

## Vox B-C v1.1.0 candidate

- Reads the delivery manifest and the three manifest-referenced CSVs.
- Validates chapter/audio references, scene IDs/order/model/status/time ranges, asset IDs/scene links/local paths/hashes/status, and transcript IDs/time ranges.
- Checks audio SHA-256 when supplied; can require it for strict intake.
- Uses FFprobe when available to compare declared and measured chapter duration; absence of FFprobe is reported as a warning unless the caller supplies another probe.
- Requires an approval log (or preserved legacy image_approvals source) and checks asset-level reviewer records when the current approval-log template is used.
- Preserves unknown CSV columns and all other source files.
- Does not claim to verify narration against waveform, license validity, visual quality, or renderability.

The source contract is marked operational candidate and requires a real delivery test. The adapter is not yet a replacement for the existing FASE C importer/preflight and has not been production-homologated.