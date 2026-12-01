# DOCUMENTARY_CHANNELS — Project Charter

**Status:** canonical project charter derived from the project instructions supplied by the user.  
**Scope:** reusable documentary-production system; independent episode workspaces.

## Mission

Build one integrated, reusable documentary-production system that can take a story from initial idea to a finished, reviewed MP4. The system must understand editorial purpose and audiovisual meaning; it must not be reduced to a generic video generator or a collection of disconnected prompts.

## One user journey, modular internals

The user invokes one central production entry point. FASE A, FASE B, FASE C and specialist Skills are internal responsibilities of one coordinated workflow, not separate user-facing projects or chats.

The reusable base contains the orchestrator, specialist Skills, reference knowledge, contracts, schemas, scripts, adapters, tests and packaging instructions. Each episode has its own independent workspace containing its topic, dossier, script, audio, visual plan, assets, approvals, render outputs and QC reports. Episode assets do not become permanent contents of the base Skill.

## Three phases

- **FASE A — Produção Editorial:** topic discovery, research, evidence, fact-checking, thesis, narrative architecture, script, chapters, narration, SEO and editorial approval.
- **FASE B — Inteligência e Direção Visual:** narration-led interpretation, channel identity/model governance, beats/scenes, asset research, storyboard, composition, prompts, motion rationale, continuity and visual approval.
- **FASE C — Execução Técnica:** intake, validation, asset preparation, timeline, engines, composition, animation, assembly, render, export and technical/audiovisual QC.

The phases share state and contracts but retain their own authority. No phase silently edits an approved artifact owned by another phase.

## Channel governance

Global Dossiers has exactly five official visual models, with one model selected and locked per episode. FLAT VECTOR 2D is a module inside MIXED MEDIA MOTION GRAPHICS, not a sixth model.

Fern-TV is an editorial/narrative reference. Fern's own visual identity remains undefined and unapproved. Its visual knowledge-transfer playbook is provisional reference material only.

## Production invariants

- Approved narration/audio is immutable. Visual planning and editing adapt to the real audio; audio is never shortened, accelerated, stretched or reordered to fit images.
- Current visual generation is image-first: Text-to-Image, review/approval of the still, then Image-to-Video when needed. Text-to-Video is not permitted under current project rules.
- Each generative Image-to-Video segment is limited to five seconds per generation.
- Google Flow generation is a manual user intervention unless a verified integration is later approved.
- Real documentary assets require source, context, provenance and rights tracking. Generated or reconstructed visuals must not be presented as authentic evidence.
- Quality and evidential value take priority over volume or generic AI-generated content.

## Tooling and delivery

The architecture is agent- and provider-neutral. Codex is a later implementation/operator, not the owner of the architecture. Prefer free/local tools where they meet the requirement, but study paid tools as references and evaluate whether their useful functions can be reproduced locally. Python, FFmpeg, Remotion, Blender and other engines are selected only when their capabilities are verified for the required output.

GitHub is the canonical source for project code, Skills, contracts, schemas, tests, documentation and decision records. The final base should be delivered as a reusable ZIP. When local installation or updates are needed, prefer one consolidated package and one PowerShell block rather than file-by-file manual copying.

The principal episode deliverable is the final MP4. A separate episode ZIP may be supplied for reproducibility and local rendering.
