# Agent Skill Completion Standard

**Version:** 1.0.0  
**Applies to:** all canonical packages under `AGENT_SKILLS/`  
**Purpose:** define what "finished" means before a Skill is considered production-ready.

## 1. Status vocabulary

- **DRAFT:** outline or initial instructions; important operational decisions are missing.
- **AUTHORED:** complete human-readable procedure exists, but acceptance evidence is incomplete.
- **STATIC_VALIDATED:** package metadata, links/paths, required content and deterministic checks pass in CI.
- **RUNTIME_TESTED:** a supported agent discovers and invokes the Skill against a controlled fixture.
- **INTEGRATION_TESTED:** the Skill completes its owned workflow across its declared tools/contracts and returns verifiable artifacts.
- **PRODUCTION_HOMOLOGATED:** a representative production task passes the approved acceptance criteria in the target environment with human review where required.

Never promote a Skill based only on file presence, prose quality or metadata validation.

## 2. Mandatory package contract

Every `SKILL.md` must make these items explicit. They may use domain-specific headings, but the content must be unambiguous.

1. **Identity and activation:** valid frontmatter; clear task triggers and exclusions.
2. **Purpose and authority:** responsibility, owner, scope, and what the Skill must not change.
3. **Inputs and preconditions:** required identifiers, source artifacts, versions, approvals, permissions and environment checks.
4. **Authoritative references:** exact repository paths, versions, and precedence when references conflict.
5. **Procedure:** ordered, actionable steps with decision points and stop conditions.
6. **Tools and capabilities:** provider-neutral intent, declared dependencies, required capabilities, authorization and cost boundaries.
7. **Outputs:** exact deliverables, status vocabulary, artifact/manifest fields, hashes or evidence as applicable.
8. **Validation and acceptance:** measurable checks, pass/fail conditions, and evidence to retain.
9. **Failure and recovery:** bounded retries, escalation owner, partial-result handling and no-silent-fallback rules.
10. **Example:** at least one realistic invocation or input/output example, clearly marked illustrative when not executable.
11. **Tests:** deterministic fixture/test or a manual runtime acceptance procedure. State what is not yet tested.
12. **Portability:** assumptions about agent discovery, operating system, tools and provider APIs; no vendor-specific dependency unless explicitly scoped.

A section may be shared by reference only when the Skill names the exact authoritative document and the inherited requirement is directly applicable. Do not add boilerplate headings that merely repeat unrelated material.

## 3. Cross-Skill rules

- The orchestrator routes work; it does not override phase authority.
- FASE A owns editorial truth and approved narration.
- FASE B owns visual interpretation and approval.
- FASE C owns technical execution and render QC.
- Global Dossiers locks exactly one of its five models per episode; Flat Vector 2D is a Mixed Media module.
- Fern uses its own evidence-grounded, episode-specific direction and is not forced into the Global Dossiers catalog.
- Approved narration/audio remains immutable downstream.
- Provider availability, credentials, quotas and local engine support must be checked at execution time.
- Descriptive visual intent is not an executable camera/motion command unless a validated adapter maps it.
- A generated or reconstructed visual must not be represented as authentic archival evidence.
- No external account connection, credit-consuming operation, publishing action or destructive filesystem operation without explicit authorization.

## 4. Completion checklist

A Skill is ready for static validation only when:
- frontmatter name matches its directory and description is actionable;
- all mandatory contract dimensions are covered in the Skill or exact inherited references;
- referenced paths exist;
- no malformed literal escape sequences or stale model IDs remain;
- examples and acceptance checks are present;
- provider and runtime limits are explicit.

A Skill is runtime-tested only after an agent discovers and invokes it. Record agent/product version, invocation, fixture/input hash, output artifacts and result.

## 5. Evidence record

For each Skill, retain:
- Skill ID and version/commit;
- status from the vocabulary above;
- validation method and date;
- fixture/input and output artifact references;
- agent/tool versions and capability evidence;
- known limitations, unresolved failures and human approval.

## 6. Current project boundary

The current repository can prove static checks and repository-level tests. It cannot prove Codex discovery, Flow account access, Remotion/Blender execution, local GPU support, image quality or production episode acceptance until those tests are run in the target environment.
