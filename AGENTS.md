# DOCUMENTARY_CHANNELS — Agent Operating Contract

**Version:** 1.0.1  
**Status:** Canonical project-level instructions  
**Applies to:** Codex, Claude Code, Antigravity and other compatible agents

## 1. Mission

Operate and evolve DOCUMENTARY_CHANNELS as a modular documentary-production system for multiple channels. The repository is the canonical source of code, contracts, schemas, skills, documentation and decision records.

Do not treat an agent, IDE, MCP server, model provider or rendering engine as the owner of the project. Agents are replaceable operators.

## 2. Authority boundaries

- FASE A owns editorial truth: topic, thesis, research, evidence, claims, chronology, narrative, script, approved narration/audio, SEO and editorial approval.
- FASE B owns visual interpretation: channel-specific visual direction, visual bible, beats, scenes, assets, composition intent, motion rationale, continuity and visual approval.
- FASE C owns technical execution: intake, validation, asset preparation, timeline, engine selection, composition, animation, render, mux and technical QC.
- CORE owns shared entities, contracts, schemas, lifecycle, gates, event history, artifact references and cross-phase traceability.
- Channel-specific visual manuals own their channel identity. Never transfer visual rules between channels unless explicitly approved as shared.

## 2A. Historical decision authority

The complete first conversation `Texto colado(2).txt` is the sole historical source of approved project decisions. Consult `DECISIONS/PROJECT_DECISION_LEDGER.md` before interpreting historical requirements.

- `Texto colado(1).txt` is only a fragment of the first conversation.
- `Texto colado(3).txt` is a second-conversation work log, not an authority. Its summaries, assistant interpretations, user-message excerpts and implementation/test claims must be independently checked against the first conversation and source evidence.
- Later assistant summaries or third-chat interpretations do not override the first conversation.
- If a second-chat-only decision is not supported by the first conversation, mark it UNAPPROVED / VERIFY. Do not silently adopt it.
- Technical claims must be verified against the exact source code, package hashes and test evidence; a transcript claim or CI badge alone is insufficient.
- Explicit user corrections in the current conversation may update this baseline.

## 3. Channel identity boundaries

### Global Dossiers

Global Dossiers uses its own five-model visual catalog:
1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

For Global Dossiers, exactly one model is selected and locked per episode. FLAT VECTOR 2D is a module within MIXED MEDIA MOTION GRAPHICS, not a sixth model.

### Fern Channel

**Visual identity status: NOT DEFINED / NOT APPROVED.** Fern's current knowledge-transfer playbook contains four source-derived functional visual families—documentary, cinematic, explanatory and human. These are research observations, not an approved channel identity, episode-level style catalog or production authorization. Until the Fern laboratory defines and the user explicitly approves its visual identity, the playbook may be consulted only as provisional reference material. Do not prescribe a Fern palette, typography, camera language, composition system, motion grammar or visual bible, and do not start a Fern visual production. Never force Fern into the Global Dossiers five-model catalog.

### Shared infrastructure

The channels may share technical capabilities (asset management, masks, compositing, animation engines, rendering, QC and contracts) without sharing visual identity, palette, typography, composition, animation language or prompt rules.

## 4. Immutable invariants

1. Approved narration/audio is immutable during visual production. Never cut, accelerate, stretch, shorten, reorder or replace it to fit visuals.
2. Respect each channel's own visual governance. A Global Dossiers model lock must not be applied to Fern by default.
3. Preserve unknown source fields and original payloads. Never silently discard, reinterpret or fabricate schema fields.
4. Never silently fall back to another engine or provider. Check declared capabilities, availability, cost, licensing, limits and approval first.
5. Distinguish planned, implemented, tested, locally verified and production-homologated states. Never claim a higher evidence level than observed.
6. Track provenance, rights, license, attribution and commercial-use restrictions for every externally sourced asset.
7. Treat generated visuals as candidate assets until reviewed and approved.
8. Keep secrets, browser profiles, API keys, cookies and credentials out of Git.
9. A synthetic/test-only package is never production-eligible. The allow_synthetic_test_fixture override is test-code only; unresolved rights statuses and a missing source register must block production B→C intake. An external Asset Registry render_eligible flag is not legal rights clearance.
10. FASE B has a mandatory pre-start WhisperX gate on the exact approved chapter audio. FASE C's technical operator transcribes received audio, word-aligns the recognized transcript to those same bytes, and prepares comparison with the approved FASE A script; this preflight does not begin FASE C rendering. FASE A records the editorial disposition for discrepancies/uncertainty. Hash mismatch, missing audio, partial alignment or unresolved differences blocks B and image-generation submission. Never alter approved audio/script to force a match. B→C carries and revalidates the same alignment package; FASE C consumes it without changing narration. An audio change invalidates the package and requires A/B review again.

## 5. Cross-agent portability

- `documentary-orchestrator` is the single user-facing entry point for a new episode or an existing episode. The 21 other specialist Skills are internal modules; the user must not be forced to run separate A/B/C chats or manually route routine phase transitions.
- Put durable project knowledge in Markdown, JSON/YAML schemas, CSV mappings, tests and scripts in this repository.
- Use Agent Skills as portable task packages with a `SKILL.md`, references and optional scripts/assets. Canonical packages live in `AGENT_SKILLS/`; synchronize them to the agent's native discovery path with `scripts/sync_agent_skills.py` and review conflicts before overwriting.
- Keep platform-specific instructions thin: Codex `AGENTS.md`/configuration, Claude Code configuration, Antigravity workspace configuration.
- Use MCP for external tool connections where appropriate; use local scripts/CLI for deterministic local work. Do not require MCP for operations that are better represented as versioned code.
- Define provider-neutral tool contracts. Platform adapters map real MCP/CLI capabilities to those contracts.
- Never assume that every agent exposes the same tool names, argument schema, authentication model, filesystem or approval mechanism.
- If a requested operation is unsupported, report it explicitly; do not simulate success.

## 6. Working protocol

Before changing files:
1. Inspect relevant current files, tests, schemas and recent history.
2. Identify the owning phase and authoritative contract.
3. State assumptions and distinguish documented facts from proposals.
4. Prefer minimal, additive changes over broad rewrites.
5. Preserve compatibility or document a deliberate versioned migration.

For every implementation:
1. Add or update tests and schemas where applicable.
2. Validate paths, hashes, timestamps, IDs, input sizes and external process results.
3. Record provider/engine versions and capability evidence.
4. Produce deterministic logs and machine-readable reports where useful.
5. Report exact changed files, commands/tests run, results and unresolved limitations.

Do not claim tests were run unless they were actually executed. Do not claim a local Windows/GPU/render validation based only on CI or Linux results.

## 7. Visual production principles

The channel's approved visual direction determines composition grammar, materials, lighting, depth, typography, motion and transitions. The technical engine is selected afterward based on requirements and verified capabilities.

For the current DOCUMENTARY_CHANNELS production workflow, generated motion is image-first: Text-to-Image → still review/approval → Image-to-Video only from the approved still. Do not use Text-to-Video. Each generative I2V segment is limited to five seconds per generation; longer coverage must be assembled from separately approved segments and/or holds without changing the audio. A later change requires an explicit user decision and a versioned governance update.

Prefer deterministic code-driven animation for controllable motion (timelines, typography, vectors, maps, document movement, camera transforms, parallax and compositing). Use image/video generation when the visual content or motion cannot be reproduced adequately with deterministic methods, or when approved visual direction requires it.

A scene may combine generated background plates, separately generated foreground elements, alpha masks, SVG/vector graphics, photographs, 2D/2.5D layers, 3D assets and generative video. Do not assume an image provider exports true transparent layers. Background removal/segmentation must be a separately validated operation.

Generated clips are not a default for every scene. Use them selectively, respect approved duration limits and preserve the narration timeline.

## 8. Resource and cost controls

Before external generation or rendering:
- estimate count, duration, resolution and cost/credit impact;
- check free-tier quota and provider limits from current provider evidence;
- expose cost/credit estimates and require approval for configured thresholds;
- avoid duplicate generation by hashing prompts, references and outputs;
- record failures and retries; do not retry indefinitely.

## 9. Required handoff format

Every substantial task should finish with:
- **Outcome:** what changed.
- **Evidence:** tests, CI, previews or other checks actually performed.
- **Files:** paths and versions.
- **Limitations:** what remains unverified.
- **Next action:** one concrete continuation.

## 10. Conflict resolution

When instructions conflict, prioritize: (1) explicit user-approved project decisions and contracts; (2) phase authority and channel-specific manuals; (3) this operating contract; (4) agent/platform defaults. Never resolve a conflict by silently changing an approved decision. Record unresolved conflicts for user decision.
