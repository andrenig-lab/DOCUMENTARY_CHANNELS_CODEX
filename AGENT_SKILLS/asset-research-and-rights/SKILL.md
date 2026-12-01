---
name: asset-research-and-rights
description: Finds, evaluates and registers documentary assets with evidence relevance, provenance, licensing and commercial-use restrictions. Use during FASE B asset discovery or when reviewing an existing asset's origin and rights.
---

# Asset Research and Rights

## Purpose

Find assets that let viewers understand, verify, locate, compare or experience a narrated claim. Do not search only for images that are superficially related to a topic.

## Read first

- Root `AGENTS.md`.
- Approved claim ledger, research brief and scene plan.
- Channel-specific visual manual.
- `PHASE_B/ASSET_MANIFEST_SPEC_v1.0.0.md` and its proposed schema.
- Asset/source schemas and rights policy.

## Workflow

## Asset Intelligence runtime

Use the shared runtime in \`ASSET_INTELLIGENCE/\`; do not invent separate downloaders or duplicate the Core asset registry.

1. Read the full approved narration and the relevant scene/claim. The agent performs semantic interpretation: create 3–5 distinct, precise queries covering the named entity/event, primary evidence, place/geography, mechanism/object and archival context. Do not treat the raw topic title as a sufficient search plan.
2. Execute \`python ASSET_INTELLIGENCE/asset_intelligence.py search --query "<one focused query>" --media-type mixed\` for each useful query. The initial public catalogs are Wikimedia Commons, Library of Congress and Internet Archive. Keep provider warnings and original source-page URLs.
3. Evaluate each result against the exact narration claim and scene function. The runtime's metadata/lexical sorting is not semantic relevance scoring and is not editorial verification. Record whether it is DIRECT_EVIDENCE, CONTEXT_ONLY, EXPLANATORY or RECONSTRUCTION_REFERENCE; do not infer direct evidence from topical similarity.
4. Apply the documented six-dimension rubric with `python ASSET_INTELLIGENCE/asset_intelligence.py score --relevance N --authenticity N --context-match N --source-quality N --visual-value N --license-clarity N --rights-status UNKNOWN|PENDING|CLEARED|RESTRICTED|PROHIBITED`. Weights: relevance 25%, authenticity 20%, context match 20%, source quality 15%, visual value 10%, license clarity 10%. This is triage only; it never approves publication. License clarity below 3, any unresolved rights status, authenticity below 3 or context match below 3 must remain blocked/pending.
5. For Internet Archive items, resolve a public file with `python ASSET_INTELLIGENCE/resolve_internet_archive.py --identifier "<item-id>" --media-type video`. Do not guess a download URL. A provider search result alone is not a local file.
6. Download only from the runtime's HTTPS host allowlist using the `download` command. Preserve the original filename where possible. Never bypass authentication, paywalls, access controls or provider restrictions.
7. Run `inspect` on downloaded images/videos. For video, sample representative frames with `--sample-frames 5`; visually review the frames with the available multimodal model and record what they actually depict, relevant time ranges, uncertainty and mismatches. Metadata inspection alone is not visual-content analysis.
8. For PDFs, use `extract-pdf`. The runtime extracts embedded raster images and renders complete pages to capture vector diagrams/charts. Record the PDF page number and original source for every extracted item.
9. Append candidate/download/inspection details with `append_inventory` and register source/asset through `ASSET_INTELLIGENCE/core_adapter.py` / the existing CoreService. Keep the source record linked to claims and scenes.
10. Keep rights and approval states at `UNKNOWN` or `PENDING` until reviewed. A rights notice from Wikimedia, LOC or Internet Archive is not legal clearance. Never auto-approve a download. Bind final approval to the exact delivered SHA-256.
5. For Internet Archive items, resolve a public file with \`python ASSET_INTELLIGENCE/resolve_internet_archive.py --identifier "<item-id>" --media-type video\`. Do not guess a download URL. A provider search result alone is not a local file.
6. Download only from the runtime's HTTPS host allowlist using the \`download\` command. Preserve the original filename where possible. Never bypass authentication, paywalls, access controls or provider restrictions.
6. Run \`inspect\` on downloaded images/videos. For video, sample representative frames with \`--sample-frames 5\`; visually review the frames with the available multimodal model and record what they actually depict, relevant time ranges, uncertainty and mismatches. Metadata inspection alone is not visual-content analysis.
7. For PDFs, use \`extract-pdf\`. The runtime extracts embedded raster images and renders complete pages to capture vector diagrams/charts. Record the PDF page number and original source for every extracted item.
9. Append candidate/download/inspection details with \`append_inventory\` and register source/asset through \`ASSET_INTELLIGENCE/core_adapter.py\` / the existing CoreService. Keep the source record linked to claims and scenes.
10. Keep rights and approval states at \`UNKNOWN\` or \`PENDING\` until reviewed. A rights notice from Wikimedia, LOC or Internet Archive is not legal clearance. Never auto-approve a download. Bind final approval to the exact delivered SHA-256.

The runtime supports public-catalog discovery, bounded downloads, file hashing, metadata inspection, video frame sampling, PDF extraction/page rendering and Core registration. It does not currently provide embedding/vector search, automatic legal interpretation or a dedicated vision-model API adapter. Where a required operation is not available, report it instead of simulating success.

1. For each scene/claim, define exactly what the viewer needs to see and why.
2. Prioritize primary sources, institutional archives, original records, official reports, research publications and credible specialist sources.
3. Open the original source where available; a search snippet is not source verification.
4. Record title, creator/institution, URL, publication/access dates, source type, relevant passage/timecode, context and what it does/does not prove.
5. Separate direct evidence from contextual imagery, illustration, reconstruction and generated material.
6. Identify rights holder separately from source host. Record license, commercial-use status, attribution, modification restrictions and unresolved permissions.
7. Verify that the downloaded file is the same asset described by the source; record hash, dimensions, duration and local path.
8. Score relevance, authenticity/context, quality, rights certainty and scene fit using the project's current rubric. Do not invent a score if the rubric is unavailable.
9. Mark unknown provenance, date, license or context as UNKNOWN/PENDING. Do not upgrade confidence without evidence.
10. If suitable evidence is unavailable, propose an explicitly labeled reconstruction, diagram or generated illustration rather than implying authenticity.

## Asset classes

Use explicit classifications such as:
- authentic archive/documentary evidence;
- contextual reference;
- interview/testimony;
- map/geospatial source;
- chart/data source;
- illustration/diagram;
- reconstruction;
- AI-generated image/video;
- original programmatic graphic.

## Output

Update source register, asset manifest, claim-to-source-to-asset-to-scene relationships, rights status and research report. Include URLs and exact evidence references.

## Prohibited

- Treating access as permission.
- Assuming short clips are automatically fair use.
- Presenting reconstruction/AI imagery as authentic archive.
- Using an image solely because it matches the topic superficially.
- Inventing author, date, license, URL or evidence.

## Validation and acceptance

For every selected asset, record asset ID, creator/rights holder when known, source URL or acquisition path, source date/context, asset type, license/permission basis, permitted uses, attribution requirement, territory/term restrictions when relevant, modifications, provenance and review status. Distinguish public availability from permission to reuse. A rights status must be one of the project's documented values; if no applicable enum exists, mark it unresolved rather than inventing a canonical value. Reject an asset from production when the rights basis is unknown or incompatible with the intended publication. For the active Global Dossiers/Vox B→C handoff, record the SHA-256 of the exact reviewed file in `approved_sha256`; the final delivered bytes must match this hash. Any edit, recompression or replacement after approval requires a new review and updated approval hash. For Fern or another channel, use its own approved content-binding field and handoff contract rather than assuming the Vox field name.

## Production rights gate

Treat UNKNOWN, PENDING, BLOCKED, UNVERIFIED, NOT_VERIFIED, NOT_CLEARED and TEST_ONLY as unresolved. They must block production B→C intake. TEST_ONLY is permitted only inside a clearly classified synthetic fixture with the explicit test-only importer override; the resulting report must retain rights_clearance_gate_passed=false. A missing source register is a hard error. Never treat an external Asset Registry render_eligible flag as proof of legal clearance. The project's B→C importer enforces this policy; do not bypass it by calling the external Execution Core directly with a production adapter.

## Example and acceptance test

For a historical photograph found on a public archive website, record the archive page and the photograph's own catalog identifier, identify the credited creator/rights holder if supplied, capture the stated rights/usage notice and mark the asset pending review if the notice is ambiguous. The test passes only when another reviewer can reopen the source and understand the permission basis and any attribution obligations without relying on the original researcher's memory.

## Failure and recovery

If the source page is unavailable, rights notice is ambiguous, provenance is incomplete or a license conflicts with the intended use, do not label the asset cleared. Search for an authoritative rights record or request review from the project owner. Do not remove watermarks, bypass access controls or infer permission from search-result thumbnails.
