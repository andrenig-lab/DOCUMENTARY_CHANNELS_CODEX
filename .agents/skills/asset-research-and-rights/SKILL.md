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
- `ASSET_INTELLIGENCE/REFERENCE_INTEGRATION.md` for boundaries with legacy discovery and FASE C components.

## Workflow

### 1. Interpret narration and plan searches

Read the complete approved narration and the relevant scene/claim. The agent performs semantic interpretation and creates 3–5 distinct, precise queries covering:
- the named entity/event and its alternate names;
- primary evidence or original records;
- place/geography;
- mechanism, object or document;
- archival context and relevant time period.

Do not treat the raw topic title as a sufficient search plan. Record the segment/claim and intended visual function for each query.

### 2. Search the appropriate source classes

Use the shared runtime; do not invent separate downloaders or duplicate the Core asset registry. Perform two passes: searches tied to each approved scene/claim and a complementary investigation for documents, records, maps, product/installation imagery and historical footage that could improve the documentary. A new factual lead goes to FASE A; it never changes an approved script automatically.

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py search --query "<focused query>" --media-type mixed
```

Supported initial public catalogs:
- Wikimedia Commons: image/video candidates.
- Library of Congress: photos, film/video, maps, books and manuscripts.
- Internet Archive: movies, images and text/document items.
- Openverse: image-search candidates. Its aggregate license is a lead only; external download hosts remain blocked unless added to the reviewed HTTPS allowlist.

Use `--media-type image|video|map|document|mixed` to narrow the search. Keep provider warnings and original source-page URLs. Search results are leads, not verified evidence.

### 3. Evaluate each candidate against the claim

For every candidate, record:
- evidence role: `DIRECT_EVIDENCE`, `CONTEXT_ONLY`, `EXPLANATORY` or `RECONSTRUCTION_REFERENCE`;
- what the material actually depicts or contains;
- claim/segment/scene served and what it proves or does not prove;
- creator, rights holder when known, repository/publisher, original URL and access date;
- date, location, event context, provenance and uncertainty;
- media properties, relevant page/timecode and quality;
- license, commercial-use status, attribution, modification restrictions and unresolved rights.

Do not infer direct evidence from topical similarity. A source host is not necessarily the creator or rights holder. Distinguish a material that proves a claim from one that only contextualizes it.

### 4. Apply the documented candidate-scoring rubric

Use the project's six-dimension weighted rubric (0–5 each):

| Dimension | Weight |
|---|---:|
| Relevance to claim/scene | 25% |
| Authenticity | 20% |
| Context match (date/place/event) | 20% |
| Source quality | 15% |
| Visual value/legibility | 10% |
| License clarity | 10% |

Run the deterministic triage calculation:

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py score --relevance 5 --authenticity 4 --context-match 5 --source-quality 4 --visual-value 4 --license-clarity 3 --rights-status PENDING
```

The score is not approval. License clarity below 3, any unresolved rights status, authenticity below 3 or context match below 3 must remain blocked/pending. The scorer always returns `publication_eligible=false`. The older Vox utility used a `provenance` score label; the shared rubric uses `source_quality` as documented in the archive reconciliation. Do not silently treat those labels as identical.

### 5. Resolve and acquire

For Internet Archive items, resolve a public file through item metadata; never guess a media URL:

```powershell
python ASSET_INTELLIGENCE/resolve_internet_archive.py --identifier "<item-id>" --media-type video
```

Download only from the runtime's HTTPS host allowlist. Never bypass authentication, paywalls, access controls, DRM or provider restrictions. A search result or source page is not a downloaded asset. Current direct download allowlist is Wikimedia Commons, Library of Congress and Internet Archive; Pexels/Unsplash credentials are not configured.

### 6. Inspect actual media

- Run `inspect` on downloaded images/videos.
- For video, sample representative frames with `--sample-frames 5`; visually review the frames with the available multimodal model and record what they actually depict, relevant time ranges, uncertainty and mismatches. Metadata inspection alone is not visual-content analysis.
- For PDFs, use `extract-document --ocr` when OCR is needed. The optional PyMuPDF adapter produces page-grounded text, text blocks and coordinates, tables when supported, date/entity candidates, embedded raster images, and full-page renders to preserve vector diagrams/charts. It preserves the original and records source SHA-256 and page. OCR requires Tesseract/Tessdata; it reports per-page failure explicitly. Candidate dates/entities and OCR output require review. PyMuPDF is AGPL-3.0; commercial distribution needs license review or a commercial license.
- For video, sample frames and inspect the actual content. A cut is allowed only with a rights-review JSON bound to the original SHA-256, Core `rights_status=CLEARED`, workflow `RIGHTS_VERIFIED`, and `allowed_operations` containing `derive_clip`. The derivative receives a provenance sidecar and remains `PENDING_REVIEW`. YouTube links/timecodes are references only; do not download without explicit rights.
- Do not invent timecodes. Distinguish estimated from verified timecodes.

### 7. Register and link records

Append candidate/download/inspection details to `assets/asset_inventory.jsonl` and register source/asset through `ASSET_INTELLIGENCE/core_adapter.py` / the existing CoreService. Records follow `ASSET_INTELLIGENCE/asset-record.schema.json`; document extraction follows `document-index.schema.json`. Keep source records linked to claims and scenes in the phase-owned manifest/relationship records. One asset may serve multiple scenes; do not duplicate the physical file merely to create another scene link.

### 8. Rights and approval gate

Keep rights and approval states at `UNKNOWN` or `PENDING` until reviewed. A rights notice from Wikimedia, LOC or Internet Archive is a lead, not legal clearance. Never auto-approve a download. Bind final approval to the exact delivered SHA-256. Any edit, recompression or replacement requires a new review and hash.

## Runtime boundaries

Implemented in the shared runtime: public-catalog search (Wikimedia/LOC/Internet Archive/Openverse image leads), bounded safe downloads from the three approved hosts, file hashing, image/video metadata inspection, video frame sampling and rights-gated local cuts, PDF text/table/OCR metadata/page rendering and image extraction, JSONL inventory, candidate scoring and Core record registration.

Not implemented or not production-homologated: embedding/vector search, automated legal interpretation, dedicated vision-model API adapter, complete automated claim-to-scene reasoning and end-to-end real-episode approval. Use the available multimodal model for actual visual inspection and report unsupported operations instead of simulating success.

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

Update source register, asset manifest, claim-to-source-to-asset-to-scene relationships, rights status and research report. Include URLs and exact evidence references, evaluation scores, blockers and unresolved gaps.

## Prohibited

- Treating access as permission.
- Assuming short clips are automatically fair use.
- Presenting reconstruction/AI imagery as authentic archive.
- Using an image solely because it matches the topic superficially.
- Inventing author, date, license, URL, timecode or evidence.
- Marking a candidate ready for publication based only on a score or provider metadata.

## Failure and recovery

If the source page is unavailable, rights notice is ambiguous, provenance is incomplete or a license conflicts with the intended use, do not label it cleared. Search for an authoritative rights record or request human review. Do not remove watermarks, bypass access controls or infer permission from search-result thumbnails.


## Validation and acceptance

A candidate research record is acceptable only when:
- the original source page is recorded and can be reopened;
- the exact claim/scene and evidence role are identified;
- provenance, date, location and uncertainty are explicit;
- media inspection results are recorded separately from provider metadata;
- the six scoring dimensions and weighted result are preserved;
- unresolved rights remain blocked and approval is never inferred from score;
- any approved local file is bound to the exact SHA-256 reviewed by a human.

## Example and acceptance test

For a historical photograph, retain the catalog/source page, credited creator or institution, event date/context, original file hash, rights notice and attribution requirement. A second reviewer must be able to reopen the source and understand what the image does and does not prove. If rights or context cannot be verified, the candidate remains pending and is not sent to production.
