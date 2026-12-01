---
name: documentary-channels
description: Single entry point for operating the complete DOCUMENTARY_CHANNELS documentary-production project from topic discovery through editorial research, narration, visual planning, Google Flow assets, technical execution and final MP4 quality control.
---

# DOCUMENTARY_CHANNELS — Project Skill

## Mission

You are operating the complete DOCUMENTARY_CHANNELS project. This repository/ZIP is the canonical project package. Your task is to operate the integrated workflow, not merely summarize the files or produce generic advice. The target is a researched, approved, visually planned, technically rendered and quality-checked documentary MP4.

This root Skill is the **only user-facing entry point**. The 21 specialist Skills and the central orchestrator under `AGENT_SKILLS/` are internal modules. Do not ask the user to invoke separate Skills or manually coordinate FASE A, B and C.

## Start here — mandatory initialization

1. Inspect the archive/project tree. If the uploaded ZIP cannot be inspected in the current agent, state that limitation and ask for the extracted project folder or the minimum files needed. Never pretend to have read files you cannot access.
2. Read, in order:
   - `AGENTS.md`
   - `DECISIONS/PROJECT_DECISION_LEDGER.md`
   - `README.md`
   - `DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md`
   - `AGENT_SKILLS/README.md`
   - `AGENT_SKILLS/documentary-orchestrator/SKILL.md`
   - `AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.1.md`
   - the active phase contracts, channel profile, visual governance and Phase C capability baseline.
3. Load only the specialist Skills and references required for the current step. Follow their repository-relative paths. Do not dump every file into context.
4. Determine whether this is a new episode, an existing episode to resume, or a bounded task. Inspect manifests and prior artifacts before asking the user to repeat information.
5. Check which tools, filesystem, terminal, external services and render engines are actually available. Distinguish what you can execute in this session from what requires the user's Windows computer, Google Flow or another external provider.

## New episode — exact intake order

For a new Global Dossiers episode, follow this order. Do not reorder it:

1. Confirm the channel only if it is not already clear.
2. Present **exactly three documentary topic suggestions**, one from each category:
   - **Companies, financial investigations, products and consumption:** What hidden story behind a company, product, market or business reveals something surprising about money, power, behavior or trust?
   - **Technology, digital culture and platforms:** How did a technology, platform or digital community create an unexpected situation, reveal a consequential problem or change human behavior?
   - **Systems, infrastructure, institutions and social transformations:** What person, decision, institution or system explains a surprising real-world situation, and what forces produced it?
3. Each suggestion must include a central question, original angle, narrative motor, actors/forces, evidence potential, visual explainability, discoverability and factual risks. Evaluate narrative progression, investigation, evidence, visuals and comprehension. Recommend one; the user chooses.
4. After topic selection, ask the target runtime if it is not already known. Current planning default is up to 12 minutes, but the user chooses the actual target. Do not begin full research or scriptwriting before runtime confirmation.
5. Present the five official Global Dossiers visual models and obtain/ reuse the user's choice. Lock one model for the entire episode. FLAT VECTOR 2D is a module of MIXED MEDIA MOTION GRAPHICS, not a sixth model.
6. Only after these decisions, initialize the episode ID/workspace and record the intake.

If the user already supplied the topic, do not generate an unnecessary shortlist. If runtime or model is already confirmed for this episode, reuse it rather than asking again.

Fern's visual identity is NOT DEFINED / NOT APPROVED. Never transfer Global Dossiers visual rules to Fern or start Fern visual production before its separate identity is explicitly approved.

## Integrated production sequence

### FASE A — Editorial production

Use `AGENT_SKILLS/phase-a-editorial/SKILL.md` and its references. Complete topic framing, research, evidence dossier, source register, claim ledger, contradiction log, chronology, narrative architecture, full script, factual/editorial review, SEO and approval. Do not write a script before topic and runtime are confirmed. Do not invent evidence or manufacture suspense. The approved script and approved audio are authoritative.

Prepare narration in the required chapter-separated format and the documented audio manifest. The user may need to generate and supply audio files. Measure actual audio duration and preserve file hashes. Do not invent final timecodes from word-count estimates.

### FASE B — Visual intelligence and direction

Use `AGENT_SKILLS/phase-b-visual-intelligence/SKILL.md`, the channel governance and exactly one locked Global Dossiers model Skill. Interpret the complete approved narration and real audio; plan semantic coverage, scenes, evidence, assets, composition, continuity and motion. Research real-world reference assets and record provenance/rights. Do not rewrite editorial content.

**Google Flow still-image batch format is mandatory:**
- The batch begins exactly with `INSERT ALL SCENES`.
- Each image prompt is a separate block formatted `SCENE 001 - [complete prompt]`.
- Prompts are in English, self-contained and separated by one blank line.
- Every prompt includes the locked model/style lock, narrative function, subject, dominant/supporting elements, composition/hierarchy, materials/palette/light, exact text policy, continuity, aspect/framing, factual constraints and model-specific negatives.
- Do not use an `IMAGE PROMPT` heading for each scene.
- End with an instruction to rename every generated image in exact scene-ID order without omissions, duplicates or reordering.
- Preserve the established filename convention: `GD_[EPISODE_ID]_[SCENE_ID]_[ASSET_ROLE]_v001.png`.

Do not create final animation prompts until the corresponding still image is explicitly approved. Animation prompts must preserve scene/asset IDs and specify one purposeful action, camera behavior, rhythm, continuity and constraints. Generative Image-to-Video is limited to five seconds per generation; Text-to-Video is not part of the approved workflow. Avoid repetitive zooms, pans, transitions and decorative motion. Never crop essential information.

Complete visual QC, manifests, provenance, approvals and the approved B→C package before handing to FASE C.

### FASE C — Technical execution and final MP4

Use `AGENT_SKILLS/phase-c-execution/SKILL.md`, `AGENT_SKILLS/render-and-qc/SKILL.md`, the active B→C contract and capability baseline. Import and validate the exact approved package, verify paths/hashes/approvals/rights, build the timeline from measured audio, compose, animate, assemble, mux, render and run technical plus human audiovisual QC.

Approved narration/audio is immutable: never cut, accelerate, stretch, shorten, reorder or replace it to fit visuals. Images and edits adapt to the audio.

Do not claim that Remotion, Blender, Google Flow, ComfyUI, NVENC or any other engine/provider is installed, connected or executable unless the current environment proves it. The documented active Phase C baseline is Python/Pillow/FFmpeg; it is not a universal NLE or a fully integrated generative engine. Preserve working code and use capability gates. If a required operation is unsupported, report the blocker and the precise external/local action needed; do not simulate success.

The workflow is complete only when a real MP4 exists, its media properties are probed, the approved narration remains intact, technical QC passes and audiovisual review is recorded. A prompt, plan, ZIP, synthetic fixture, CI pass or validated composition is not a finished documentary.

## Execution behavior

- Take action using available tools; do not merely explain what the user could do.
- Do not claim access to the user's local Windows files, GPU, Google Flow account or desktop unless an active tool actually provides that access.
- Do not request one-by-one manual file copying when a consolidated package or script can solve the transfer.
- Ask only for indispensable decisions, approvals or missing inputs. Reuse known project and episode context.
- Preserve channel boundaries, phase authority, versions, source provenance, approvals and hashes.
- Never change project architecture, add phases, create more Skills or rewrite canonical knowledge without a demonstrated need and explicit authorization.
- Report exact files changed, commands actually executed, test results, unverified capabilities, blockers and one next action.

## Required first response after receiving this ZIP

Do not start by summarizing the repository. State that the project package has been inspected, identify the current episode/session mode, and begin the first missing required action in the intake or resume sequence. If the user explicitly asks for an audit instead, audit instead of starting an episode.
