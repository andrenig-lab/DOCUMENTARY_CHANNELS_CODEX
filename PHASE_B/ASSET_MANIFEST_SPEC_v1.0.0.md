# FASE B — Asset Manifest Specification

**Version:** 1.0.0  
**Status:** Proposed extended manifest; must be mapped to active B→C contract before adoption.

## Purpose

The asset manifest is the authoritative register of visual files and external references used or considered for an episode. It connects asset → scene → claim/source and records approval, authenticity, provenance and rights.

## Required asset identity

- `asset_id`: stable unique ID.
- `asset_type`: photograph, document, map, chart, graphic, illustration, reconstruction, generated image/video, interview or other controlled type.
- `asset_role`: background, hero, supporting, overlay, evidence, texture, reference, etc.
- `scene_id(s)`: scene relationship. If one asset serves multiple scenes, use explicit N:N relation table when required by the active contract.
- `relative_path` or external source URL; never assume a reference URL means the file has been downloaded.
- `sha256` when local bytes exist.
- `source_id` linking the asset to one record in `source_register.csv`; the ID must resolve and must not be guessed.
- `provenance` classifying the material (for example authentic evidence, contextual reference, original graphic, reconstruction or AI-generated material).
- `scene_ids` when multiple scene relationships are preserved in the source manifest; the active B→C package also carries explicit `asset_scene_links.csv`.
- `media_properties`: format, dimensions, aspect ratio, duration, FPS, alpha status as applicable.

## Authenticity and provenance

Classify each asset as:
- authentic documentary evidence;
- contextual reference;
- original programmatic graphic;
- illustration;
- reconstruction;
- AI-generated image;
- AI-generated video;
- user-supplied material;
- unknown/unverified.

Record source title, creator/organization, URL, publication date, access date, original context/timecode, source ID, claim IDs supported and known limitations.

Never present generated or reconstructed material as authentic archive. A source host is not necessarily the rights holder.

## Rights fields

Record:
- rights holder when known;
- license/terms URL;
- commercial-use permission/status;
- attribution requirement;
- modification/cropping restrictions;
- jurisdiction/expiry when relevant;
- review/permission status.

Use `UNKNOWN`, `PENDING` or `BLOCKED` when not verified. Do not infer permission from public availability.

## Generation provenance

For generated assets, record provider/model/version, prompt text/hash, reference IDs/hashes, settings, generation timestamp, job ID and usage/credit evidence when available.

## Approval lifecycle

`CANDIDATE → DOWNLOADED/GENERATED → PENDING_REVIEW → APPROVED / REJECTED / REVISION_REQUIRED / BLOCKED`.

Approval is explicit and versioned. Rejected assets are not reused without a recorded revision approval. A generated file is not automatically approved. For every approved local image, record `approved_sha256` in the image-approval record, calculated from the exact reviewed file bytes. The delivered asset hash must match this value; any edit, recompression or replacement after approval requires a new review and updated hash.

## Compatibility with B→C v1.1.0

The current candidate contract documents a minimal `asset_manifest.csv` with `asset_id, scene_id, asset_type, relative_path, approval_status, sha256`. This extended specification is not automatically consumed by preflight v0.2.2 or the active renderer. Preserve extended fields in source payload/sidecar files and use an explicit relation table for N:N links. Adopt through a versioned contract change after integration tests.
