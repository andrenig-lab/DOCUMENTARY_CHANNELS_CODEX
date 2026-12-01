# Vox + iGeek Documentary — Process Findings v1.0.0

**Purpose:** preserve the mechanisms learned from the reference systems without adopting their projects, codebases or provider dependencies as the foundation of DOCUMENTARY_CHANNELS.

## 1. iGeek Documentary — observed process

The iGeek Skill separates a high-level production instruction from visual references and specialized execution scripts. Its observed workflow is:

1. suggest/select a topic;
2. define runtime;
3. research and write the documentary;
4. receive completed audio;
5. estimate/align timing;
6. plan visual surfaces and composition;
7. render visual sequences;
8. perform sound design, assembly and mux;
9. inspect contact sheets and correct defects.

### Specialized components observed

- board_engine.py: investigative-board composition using cards, photos, documents, maps, threads, red annotations and continuous camera movement. Its coordinate logic can connect lines to transformed/rotated elements.
- vintage_engine.py: separate 2D engine for schematic maps, silhouettes, side-view scenes, title cards and film effects.
- align_timing.py: estimates sentence starts using speech duration and pauses detected by FFmpeg. The supplied script contains episode-specific text/data; it is not a universal transcript aligner.
- sound_bed.py: programmatic sound-bed generation.
- mix_and_mux.sh and splice.sh: sequence assembly, audio mixing and export.

### Limits

The board engine is specialized for an investigative-board aesthetic; it does not implement all five Global Dossiers models. Approximate pause-based timing is not final word-level alignment. Documentation promises must be checked against actual script behavior. Synthetic render output does not establish real-episode quality.

### Adaptable lessons

- separate orchestration from specialized engines;
- keep deterministic composition logic where possible;
- document each engine's actual capabilities and inputs;
- distinguish estimated timing from audio-derived timing;
- use contact sheets and explicit QC evidence;
- preserve narration during mux/assembly.

## 2. Vox — observed process

The Vox repository presents a more extensive production workflow:

1. initial wizard/configuration;
2. topic research;
3. research of real visual references for people, objects, products and places;
4. style-reference creation;
5. narration/script blocks;
6. storyboard and shot planning;
7. material/cost planning;
8. generation and production;
9. assembly and delivery;
10. project/manifest state recording.

The valuable learning is the orchestration and traceability, not the specific external generation provider.

### Four mechanisms to preserve as design patterns

**Style Key.** A visual reference image or board is reused across the episode, accompanied by written rules. In DOCUMENTARY_CHANNELS, the Style Key is an episode-level approved reference board/image plus the selected model's written manual. It supplements, never replaces, the complete model manual.

**Through-line object.** A recurring object or visual motif can evolve through the narrative and connect otherwise separate scenes. In DOCUMENTARY_CHANNELS this is optional and must be justified by the story; never force it into every episode.

**Reference Assets.** Research real people, places, products, institutions and objects before writing generation prompts. Record source, context, identity confidence, rights and intended use. This is required when documentary accuracy depends on a real subject.

**Manifest/state.** Record episode IDs, blocks, narration, asset IDs, generation jobs, attempts, errors, approvals, file paths, hashes and results. This supports resumption without repeating completed work. DOCUMENTARY_CHANNELS uses the Core episode state and versioned handoff contracts for this purpose.

### Failure lesson

A Vox assembly revision replaced rather than mixed an audio track, causing original clip audio to be lost. The project must explicitly define audio-mix behavior and test that the approved narration remains present after every assembly stage.

## 3. Topic Intelligence v2.1 — observed process

The package provides candidate discovery, public benchmarking, evidence inventories, source tracking, contradiction checks, evaluation/scoring and post-publication learning.

Adaptable:
- explore multiple candidate stories internally;
- evaluate evidence sufficiency and originality;
- benchmark public topics and comparable videos with dated source snapshots;
- record contradictions and uncertainty;
- distinguish public views from private CTR/retention;
- use post-publication data only when authorized analytics are actually available.

Not adopted automatically:
- its date-first intake question;
- its numerical scoring weights;
- its cadence/calendar rules;
- any assumption that public view counts prove click-through or retention.

The approved DOCUMENTARY_CHANNELS intake order is duration → one of the five models → topic suggestions → user topic choice. Fern-derived narrative patterns guide editorial shape; market research is supporting evidence.

## 3A. Mapping of the eight recovered Vox prompts

The source prompt library contains eight process prompts. Their procedures are mapped into the project Skills rather than copied as a single monolithic prompt:

| Recovered prompt | Process | DOCUMENTARY_CHANNELS owner |
|---|---|---|
| Prompt 01 — narration to visual plan | Read full narration, identify claims and ideas, plan complete scene coverage, record evidence and continuity | phase-b-visual-intelligence |
| Prompt 02 — approved images to animation | Define motion intent; choose HOLD, procedural/2D, 2.5D, 3D, hybrid or I2V; the approved-still gate applies only to I2V; max 5s per I2V generation | phase-b-visual-intelligence + motion-design; generative-video when I2V is selected |
| Prompt 03 — visual audit | Check narration coverage, factual accuracy, model consistency, variety, legibility, provenance and audio immutability | visual-planning-qc + phase-b-visual-intelligence |
| Prompt 04 — semantic analysis | Decompose narration into atomic claims and classify FACT/INTERPRETATION/HYPOTHESIS/OPINION/UNCERTAIN | phase-a-editorial |
| Prompt 05 — evidence research | Open and verify sources, triangulate critical claims, record evidence and uncertainty | phase-a-editorial + asset-research-and-rights |
| Prompt 06 — evidence to scene | Link claim/source/asset/scene and select an honest visual representation | phase-b-visual-intelligence |
| Prompt 07 — asset discovery | Find primary/reference/stock assets, verify source and rights, avoid claiming a download not completed | asset-research-and-rights |
| Prompt 08 — asset selection | Choose the asset by evidential fit, record provenance/license and link to claims/scenes | asset-research-and-rights + asset manifest |

This mapping is a process adaptation. It does not make the original prompts normative, nor does it override the approved phase contracts.

## 4. DOCUMENTARY_CHANNELS adaptation

| Reference mechanism | Project adaptation | Status |
|---|---|---|
| iGeek specialized engines | engine-neutral capability registry and specialized adapters | Architecture approved; runtime implementation pending |
| iGeek approximate timing | measured audio is temporal authority; word-level timing only when derived/validated | Project rule |
| iGeek contact sheets/QC | explicit visual and technical QC artifacts | Adopted as a quality requirement |
| Vox initial wizard | central orchestrator asks duration and model, then presents original topic shortlist | Added to central orchestrator |
| Vox Style Key | optional approved episode Style Key paired with model manual | Added to Phase B Skill |
| Vox through-line object | optional recurring motif when narratively justified | Added to Phase B Skill |
| Vox reference assets | source/provenance/rights research before prompts for real subjects | Added to Phase B Skill and Asset Intelligence |
| Vox manifest | episode state, IDs, versions, hashes, approvals, events and artifacts | Core/contract responsibility |
| Vox provider integration | provider-neutral architecture; manual Google Flow currently | Provider-specific dependency not adopted |

## 5. Project invariants that override reference behavior

- Exactly five Global Dossiers models; Flat Vector 2D is a module inside Mixed Media Motion Graphics.
- One model is selected and locked at episode intake.
- Still-image generation is image-first (Text-to-Image); Text-to-Video is not permitted.
- Image-to-Video is a selective method, not the universal animation foundation. The approved-base-still gate applies only to I2V requests.
- Valid motion paths include HOLD, procedural/code-driven 2D, 2.5D, true 3D, hybrid composition and selective I2V, subject to FASE C capability verification.
- Each I2V generation segment is at most five seconds per generation.
- Approved narration is immutable.
- Fern visual identity is not defined or approved; the Fern playbook is reference-only.
- No reference project's code, provider, schema or folder architecture is automatically adopted.
- A passing test or generated composition plan is not proof of a rendered documentary.

## 6. Evidence status

For current Skill ownership, contract/schema boundaries, source-code verification and exact limits of the AI GEEK five-model smoke renders, see [VOX_IGEEK_MECHANISM_TRACEABILITY_v1.0.0.md](VOX_IGEEK_MECHANISM_TRACEABILITY_v1.0.0.md).

This document records source-derived process observations and approved project adaptations. It is not evidence that all reference mechanisms are already implemented or runtime-tested. Runtime discovery, provider integration, actual rendering and audiovisual quality remain separate validation gates.
