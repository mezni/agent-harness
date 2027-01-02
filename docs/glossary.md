# Glossary — Agent Harness (`glossary.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/glossary.md` |
| **Scope** | Slice 1 (`app` team, `agent-dev-patch`, synthetic data only) through Phase 2 production |
| **Audience** | Engineering, Security (`RSSI`), IT Leadership (`DSI`), Compliance, and Product |

---

## A

* **ACA / ACA Jobs (`Azure Container Apps`):** Microsoft Azure serverless container platform hosting the five split-plane services (`ACA`) and ephemeral, offline sandbox test executions (`ACA Jobs`).
* **`AgentSpec`:** Declarative configuration defining an agent's identity, permissions, allowed tools, guardrails, and version—compiled and governed by `control-plane` rather than custom per-team orchestration code.
* **AMF (`Autorité des marchés financiers`):** Quebec financial sector regulator whose governance and risk expectations apply to insurance workloads.
* **Anti-TOCTOU (`Time-of-Check to Time-of-Use`):** Security control preventing artifacts from changing between approval and publication/merge, enforced via compare-and-swap (`CAS`) on `bundle_sha256` (`409 STALE_DIGEST`) and the PR check `HEAD == published_commit_sha`.

## B

* **`bundle_sha256`:** Canonical SHA-256 digest computed over deterministic UTF-8 JSON (`sort_keys=True`, compact separators) binding `agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, and `target_branch`.
* **`BUDGET_EXCEEDED`:** Terminal `FinOps` state triggered when a run or team reaches its hard cost cap, halting execution with **zero automatic fallback** to unauthorized models.

## C

* **CAS (`Compare-and-Swap`):** Atomic state-transition check verifying that `expected_bundle_sha256 == runs.bundle_sha256` before recording an approval or publishing a PR.
* **`control-plane`:** Authoritative governance service handling `Entra ID` `OIDC` validation, `tenant_id` isolation, kill-switch checks, `SoD`, canonical `bundle_sha256` calculation, and audit-trail writing.
* **`Copilot SDK`:** Default model/coding runtime evaluated in the Week 1 Spike (`SPK-01`–`SPK-05`) inside `worker`.

## D

* **Default Deny:** Security posture blocking all outbound domains, MCP tools, and cross-tenant access unless explicitly allowlisted.
* **DLQ (`Dead-Letter Queue`):** Phase 2 `Azure Service Bus` queue capturing failed asynchronous run or publication events for investigation and alerting.

## E

* **`Entra ID` (`Microsoft Entra ID`):** Identity provider issuing `OIDC` JWTs for portals/APIs and Managed Identities for inter-service `ACA` authentication.
* **`evals/`:** Automated evaluation suite (correctness, PII redaction, prompt-injection resistance, regression) serving as a **blocking CI gate** before promoting agent versions in Phase 2.
* **External Sandbox Supervisor (sandbox supervisor):** Trusted component outside the sandbox container that runs the prebuilt offline image, hashes raw output into `report_sha256`, and submits signed attestations **directly to `control-plane`** (bypassing `worker`).

## F

* **Fail-Closed:** Error-handling rule ensuring any exception, timeout, or ambiguity inside a guardrail immediately halts the run (`GUARDRAIL_FAIL_CLOSED`) rather than permitting uninspected data through.

## G

* **GitHub App:** Least-privilege integration (`contents: write` on `agent/*`, `pull_requests: write`, `checks: write`) whose private key resides in `Azure Key Vault`. Mints short-lived tokens and emits the required PR integrity status check.

## H

* **`HEAD == published_commit_sha`:** Required GitHub App branch-protection check verifying the PR's current `head.sha` matches the exact commit pushed by `publisher` after approval, with **no admin bypass**.
* **HITL (`Human-in-the-Loop`):** Mandatory human approval gate (`POST /v1/runs/{run_id}/approve`) required before `publisher` opens or updates a mergeable PR.

## K

* **Kill Switch:** Per-`(tenant_id, agent_name)` flag in `agent_kill_switches` allowing admins to disable an agent in **less than 1 minute** without redeploying `ACA`, blocking both run creation and PR publication (`BLOCKED_KILL_SWITCH`).

## L

* **Law 25:** Quebec privacy legislation governing personal information protection, consent, and residency requirements for applicable insurance data.

## M

* **`managed` mode:** Run mode (`POST /v1/runs`) where `worker` generates a candidate patch from `ticket_ref` using `Copilot SDK` under 3-point guardrails.
* **`mcp-gateway`:** Service mediating allowlisted internal/external tool calls via MCP and enforcing fail-closed `packages/guardrails` on prompts, tool args, and tool results.

## O

* **OIDC (`OpenID Connect`):** Identity layer over OAuth 2.0 used to validate `Entra ID` JWTs and derive `tenant_id`, `team`, `requester_id`, and roles server-side.
* **OSFI (`Office of the Superintendent of Financial Institutions`):** Canadian federal regulator overseeing banks and insurers, including technology and cyber risk expectations.
* **OpenTelemetry (`OTel`):** Observability standard correlating `trace_id` and `run_id` across all five split-plane services (`azure-monitor-opentelemetry`).

## P

* **`patch_sha256`:** SHA-256 hash of the candidate patch produced by `worker` or submitted via `vscode_submit`.
* **PIPEDA (`Personal Information Protection and Electronic Documents Act`):** Canadian federal private-sector privacy law applicable alongside provincial laws where relevant.
* **Pre-IDE Boundary:** Explicit scope limitation documenting that prompts and edits inside a developer's local `VS Code` + Copilot session occur **outside** Agent Harness redaction before `vscode_submit`.
* **`published_commit_sha`:** Git commit SHA recorded by `publisher` upon pushing `agent/<run_id>` and opening the PR; anchored to `bundle_sha256` and verified by the GitHub App status check.
* **`publisher`:** Service that re-verifies approval and `bundle_sha256`, fetches short-lived GitHub App credentials from `Azure Key Vault`, pushes `agent/*`, opens the PR, and drives the required PR status check.

## R

* **`report_sha256`:** SHA-256 hash of raw test stdout/stderr captured by the external sandbox supervisor.
* **`RSSI`:** Chief Information Security Officer (*Responsable de la sécurité des systèmes d'information*).

## S

* **Slice 1:** Initial pilot scope targeting the `app` team, `agent-dev-patch`, and **synthetic data only**.
* **SoD (`Segregation of Duties`):** Invariant requiring `approver_id != requester_id`, enforced both at the API (`403 SOD_VIOLATION`) and database (`CHECK (approver_id <> requester_id)`).
* **`SPK-01`–`SPK-05`:** The five Week 1 `Copilot SDK` Spike verification tests (egress PII redaction, tool-result prompt injection, native shell disable/redirect, fail-closed guardrail exception handling, and cross-run session isolation).
* **`STALE_DIGEST` (`409`):** Conflict error returned when a submitted `bundle_sha256` no longer matches `runs.bundle_sha256`.

## T

* **Tenant Isolation:** Server-enforced partitioning requiring `tenant_id` (derived from `Entra ID` JWT) on every database query; cross-tenant lookups return `404 RUN_NOT_FOUND`.

## V

* **`vscode_submit` mode:** Run mode where a developer submits a locally produced patch (`base_commit_sha` + `submitted_patch`), bypassing `worker` codegen while still enforcing external sandbox attestation, canonical `bundle_sha256`, `SoD`, and PR integrity checks.

## W

* **`worker`:** Execution service orchestrating `Copilot SDK` sessions without local shell access or direct attestation authority.
* **`WORM` (`Write Once, Read Many`):** Immutable, hash-chained audit archival target on **Azure Blob Storage (Immutable Blob)**. Phase 2 requires single-writer `control-plane` WORM archival before any non-synthetic/production data; Slice 1 uses PostgreSQL `audit_trail`.
