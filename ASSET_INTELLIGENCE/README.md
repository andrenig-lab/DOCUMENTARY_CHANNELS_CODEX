# Asset Intelligence

Asset Intelligence is the shared asset discovery and intake capability used by FASE B and FASE C. It is not a substitute for editorial research, channel visual governance or human rights review.

## Runtime implementation

The runtime is implemented in this folder:

- \`asset_intelligence.py\`: public catalog search, safe media download, metadata inspection, video frame sampling, PDF image extraction/page rendering and JSONL inventory.
- \`resolve_internet_archive.py\`: resolves a public Internet Archive item to a selected downloadable media file using its metadata.
- \`core_adapter.py\`: registers source and asset records through the existing DOCUMENTARY CoreService.
- \`test_asset_intelligence.py\`: isolated unit tests for provider parsing, rights-state handling, search failure isolation, download allowlists and Internet Archive resolution.

## Search workflow

The orchestrating Skill interprets the approved narration and generates several targeted searches per scene/claim. Search formulations should cover the exact entity/event, primary evidence, location/geography, mechanism/object and relevant archival footage. Do not rely on a single broad topic keyword.

Initial public providers:

1. **Wikimedia Commons** — image and video file search, including machine-readable file metadata where present.
2. **Library of Congress** — photos, film/video, maps, audio, books and manuscript collections through its public JSON API.
3. **Internet Archive** — movie and image catalog search; use the resolver to inspect an item's metadata and select a public media file.

Provider documentation: [Library of Congress JSON API](https://www.loc.gov/apis/json-and-yaml/), [Wikimedia Commons machine-readable file metadata](https://commons.wikimedia.org/wiki/Commons:Machine-readable_data), [Internet Archive search API](https://doc-tools.readthedocs.io/en/ia-test-gsod/item-search-apis.html) and [Internet Archive metadata API](https://doc-tools.readthedocs.io/en/ia-test-gsod/md-read.html). PDF extraction follows [PyMuPDF image extraction guidance](https://pymupdf.readthedocs.io/en/latest/recipes-images.html).

The providers return candidates, not approved assets. The runtime's lexical overlap is only a basic sorting aid; the agent must assess the relationship to the exact narration claim, source context and visual function. No embedding/vector database is currently implemented. Semantic query planning is performed by the documentary agent using the narration and scene context.

## Download, inspection and inventory

Downloads are restricted to HTTPS and the Wikimedia, Library of Congress and Internet Archive domains (including their subdomains), with a 500 MiB per-file ceiling. Redirect destinations are checked. Media is saved under the episode workspace; the resulting file is hashed and remains \`PENDING_REVIEW\`.

Image inspection uses Pillow when installed. Video inspection uses FFprobe; optional frame sampling uses FFmpeg. The extracted frames must be reviewed by the multimodal agent and the visual findings recorded against the asset. Metadata inspection alone is not semantic visual understanding.

PDF handling uses optional PyMuPDF:
- extracts embedded raster images and records their PDF cross-reference/page provenance;
- preserves soft masks when extracting images;
- renders full pages so vector charts/diagrams that are not embedded raster images are not missed.

Inventory is appended to \`assets/asset_inventory.jsonl\`. Use \`core_adapter.register_candidate(...)\` to persist the source and asset in the existing Core records. The adapter verifies that a downloaded file is inside the episode workspace and that its SHA-256 has not changed.

## Commands

Run from the repository root:

\`\`\`powershell
python ASSET_INTELLIGENCE/asset_intelligence.py search --query "Berlin Wall opening 1989" --media-type mixed
python ASSET_INTELLIGENCE/asset_intelligence.py download --url "https://upload.wikimedia.org/..." --output "workspace/assets/candidates"
python ASSET_INTELLIGENCE/asset_intelligence.py inspect --file "workspace/assets/candidates/example.jpg"
python ASSET_INTELLIGENCE/asset_intelligence.py inspect --file "workspace/assets/candidates/example.mp4" --sample-frames 5
python ASSET_INTELLIGENCE/resolve_internet_archive.py --identifier "archive-item-id" --media-type video
python ASSET_INTELLIGENCE/asset_intelligence.py extract-pdf --file "workspace/assets/source.pdf" --output "workspace/assets/pdf-extractions"
\`\`\`

Optional dependencies:
- \`Pillow\` for image dimensions/format inspection.
- \`PyMuPDF\` for PDF inspection, embedded-image extraction and page rendering.
- \`ffmpeg\` and \`ffprobe\` executables for video metadata and frame sampling.

The Core package remains dependency-free; these are optional Asset Intelligence runtime dependencies.

Run the isolated, network-mocked tests with:

```powershell
python -m unittest discover -s ASSET_INTELLIGENCE -p "test_*.py" -v
```

## Rights and approval invariants

- A source URL is not a downloaded asset.
- A download is not an approved asset.
- A provider's license/rights metadata is a lead for review, not legal clearance.
- The runtime never marks a candidate \`CLEARED\` or \`APPROVED\` automatically.
- Unknown or ambiguous rights remain \`UNKNOWN\`/\`PENDING\` and block production intake.
- Attribution, commercial-use terms, territory, duration and modification restrictions must be reviewed against the intended publication.
- The exact reviewed file hash must be bound to its approval. Any later edit/recompression requires a new review.
- Generated or reconstructed material must never be represented as authentic archival evidence.

## Current implementation boundary

Implemented in this repository: three public catalog adapters, metadata normalization, bounded safe downloads, file hashing, local image/video/PDF inspection, video frame sampling, PDF raster extraction/page rendering, JSONL inventory and Core record adapter.

Live technical acceptance: one real still-image path completed provider search → download → metadata inspection → JSONL inventory → Core registration, with matching SHA-256 (GitHub Actions run #3). This proves one bounded case only, not general provider reliability or rate-limit behavior. Still not production-homologated: broad provider/media-type coverage, automated multimodal visual-description adapter, hash-bound human rights/attribution approval, automated license/legal interpretation, additional stock-footage providers and full five-model visual treatment of acquired assets.


## Coverage aligned with the existing project archive

The runtime now searches the visual material classes documented in the prior Vox discovery workflow and the Visual Intelligence Engine specification:

- Wikimedia Commons: image/video candidates.
- Library of Congress: photographs, film/video, maps, books and manuscripts.
- Internet Archive: movies, images and text/document items.

Use `--media-type image|video|map|document|mixed`. `mixed` searches all supported visual/documentary classes. Search results remain candidates; provider metadata never grants permission or proves authenticity.

## Candidate evaluation

The `score` command implements the documented six-dimension triage rubric:

| Dimension | Weight |
|---|---:|
| Relevance to claim/scene | 25% |
| Authenticity/provenance | 20% |
| Context match (date/place/event) | 20% |
| Source quality | 15% |
| Visual value/legibility | 10% |
| License clarity | 10% |

Example:

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py score --relevance 5 --authenticity 4 --context-match 5 --source-quality 4 --visual-value 4 --license-clarity 3 --rights-status PENDING
```

The weighted score is triage only. Unknown/pending rights remain blocked, authenticity/context below 3 require further verification, and the scorer always returns `publication_eligible=false`. Only a separate human review can approve the exact file hash for the intended use.

## Integration with existing project components

See [REFERENCE_INTEGRATION.md](REFERENCE_INTEGRATION.md) for how this runtime reuses the earlier Vox discovery rules, the channel-specific CSV utility, the Visual Intelligence Engine requirements and the downstream FASE C Asset Registry without duplicating or replacing them.

## Task 04 additions

- Openverse provides image discovery leads. Rights remain pending, and candidate download is still constrained by the host allowlist.
- `extract-document` uses optional PyMuPDF to index page text, text-block coordinates, available tables, rendered pages and embedded images. Optional OCR is an attempt only; extracted dates/entities are heuristic leads and require review.
- `cut-video` requires a hash-bound rights review with `rights_status=CLEARED`, `workflow_status=RIGHTS_VERIFIED` and `derive_clip` in `allowed_operations`. Each derived MP4 retains source, timecode and hashes and remains `PENDING_REVIEW`.
- Schemas for asset records, document indexes and rights reviews live beside this README. See the architecture, operations and rights policy documents under `DOCUMENTATION/`.
- Tests use synthetic fixtures. They verify the extraction and rights gates, not publication clearance or a real documentary episode.
