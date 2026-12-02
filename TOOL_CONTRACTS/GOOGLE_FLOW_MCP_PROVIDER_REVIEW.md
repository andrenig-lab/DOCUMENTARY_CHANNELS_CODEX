# Google Flow MCP — Provider Review and Integration Gate

**Status:** Third-party implementations reviewed; no MCP server installed or authenticated. `BLOCKED_AGE_ELIGIBILITY` for this operator.
**Classification:** Browser/UI automation unless a verified official API is made available.

## Review result — 2026-12-02

Google's official Flow page presents Flow as a creative application for making visual media. Google's separate developer documentation describes Veo video generation through Gemini Enterprise Agent Platform / Vertex AI APIs. The reviewed official sources do not document a public API for automating the Flow application itself. Therefore this repository records Flow as unintegrated and does not use unofficial endpoints or UI automation. The third-party implementation review and its evidence boundary are recorded below.

- Flow application: https://labs.google/fx/en/tools/flow
- Veo developer API: https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-text?hl=en

### Third-party source audit and eligibility update

The required repositories were cloned and reviewed at source level. The QueirozSan/flow-mcp candidate is the closest Windows/Codex/pt-BR match and its unit/server tests passed 9/9 after a temporary local dependency install. It is MIT licensed, requires Node 20 and a local Chrome profile, and is not published as `flow-mcp@1.0.0` on npm (registry returned 404). The package login code checks only session-cookie names, but calls the browser cookie API; it does not export/store values intentionally. ParkSangGwon's and Youseefee's implementations use an undocumented Google tRPC media URL; Youseefee also suppresses `navigator.webdriver`. They were rejected under this project's explicit restrictions.

Google Flow's current official Help says a user must have verified age 18 or older. This operator is in the 13–17 age band, so this project does not install, configure, authenticate, open Flow, or generate media. No account, credit, or tool catalog was accessed. Do not use a guardian's account, cookies, proxy, alternate endpoint or any other workaround. Revisit only if an eligible operator independently owns the account and project authorization.

See [DOCUMENTATION/GOOGLE_FLOW_MCP_INTEGRATION.md](../DOCUMENTATION/GOOGLE_FLOW_MCP_INTEGRATION.md) for repository comparisons, Codex configuration facts, and evidence boundaries.

## 1. Purpose

Allow an authorized agent to automate image-generation work in Google Flow from approved FASE B prompts, download results and register assets. Google Flow is a replaceable image/video provider, not the owner of visual intelligence or the only way to generate assets.

## 2. Required operations to verify

For each candidate MCP, inspect whether it actually supports:
- connect to an already authenticated, user-authorized Flow session;
- inspect/create/select a Flow project;
- submit an image-generation prompt;
- submit reference images and supported conditioning;
- batch multiple scene prompts with preserved scene IDs;
- report asynchronous job status and errors;
- download generated images at original resolution;
- expose model/provider and generation settings;
- report usage/credits or clearly state when unavailable;
- submit image-to-video only when the approved workflow allows it;
- return stable artifact paths/URLs and metadata.

Do not infer that a repository supports an operation because its README mentions Google Flow generally. Verify source code and run a controlled test.

## 3. Security review

Before installation:
1. Inspect the exact repository URL, owner, license, recent commits and open issues.
2. Read the implementation of browser/session handling and all tool handlers.
3. Identify requested browser permissions, local filesystem access, network destinations and shell execution.
4. Confirm it does not export cookies, tokens, local storage or browser profile data.
5. Confirm credentials are not written to logs or returned to the model.
6. Prefer a dedicated user-authorized browser profile.
7. Pin a reviewed version/commit and document update policy.
8. Do not run opaque install scripts without inspection.

Reject providers that require credential exfiltration, unsafe arbitrary command execution or unexplained broad permissions.

## 4. Reliability review

Test:
- current Flow UI compatibility;
- authentication/session expiry;
- prompt submission and job polling;
- timeout and cancellation behavior;
- download integrity and naming;
- duplicate submission prevention;
- rate limits and quota behavior;
- partial failures in multi-scene batches;
- UI changes and recovery behavior.

Browser automation is fragile. On authentication/UI changes, stop and report; do not loop/retry indefinitely.

## 5. Cost and quota controls

Before a batch:
- count stills and variations;
- determine whether selected model/tier consumes credits or uses a free quota;
- verify current account-specific limits in the live UI/provider documentation;
- expose uncertainty if usage is not reported;
- require approval above configured batch thresholds;
- use prompt/reference hashes to avoid accidental duplicate jobs.

Do not hard-code free quota claims; provider policies and account entitlements can change.

## 6. Mapping to internal capability contracts

Map verified MCP operations to:
- `image.generate`
- `image.generate_variation`
- `image.use_reference`
- `image.inspect`
- `image.download`
- `video.generate_from_image` (only if verified and allowed)

If the MCP cannot implement a capability, mark it unsupported. Do not simulate success or substitute another provider silently.

## 7. Output and provenance

Every result must preserve:
- episode_id, scene_id and asset role;
- exact prompt and prompt hash;
- reference asset IDs and hashes;
- Flow project/job ID when available;
- selected model/settings when visible;
- generation timestamp;
- original downloaded file and SHA-256;
- dimensions/aspect ratio/format verified locally;
- usage/credit evidence or UNKNOWN;
- status GENERATED/PENDING_REVIEW.

Never mark a generated asset APPROVED automatically.

## 8. Integration test plan

1. One harmless still prompt with no external factual claim.
2. One reference-conditioned still.
3. One three-scene batch with preserved IDs and rename convention.
4. Download and hash verification.
5. Simulated job failure/timeout and bounded retry.
6. Verify no secret/cookie values appear in logs or tool outputs.
7. Register outputs in the asset manifest as pending review.

Do not connect the provider or spend user credits until the user explicitly authorizes the chosen MCP and test batch.
