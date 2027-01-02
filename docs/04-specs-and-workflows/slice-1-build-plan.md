# Slice 1 Build-Ready Plan — User Stories, Use Cases, Tasks (`slice-1-build-plan.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/04-specs-and-workflows/slice-1-build-plan.md` |
| **Status** | Build-ready breakdown (Slice 1) |
| **Scope** | Week 1 `Copilot SDK` Spike + Slice 1 (`app` team, `agent-dev-patch`, synthetic data only) |
| **Targets** | Azure Container Apps, canonical JSON `bundle_sha256`, external sandbox supervisor attestation, GitHub App required PR status check (`HEAD == published_commit_sha`), Phase 2 WORM |

This document extends the roadmap and workflow spec with concrete API/DB contracts, edge cases, failure modes, test fixtures, and gate criteria.

---

## 1. Detailed User Stories (with API, DB & Security Acceptance Criteria)

| ID | Persona & Role | Story | Functional & Security Acceptance Criteria | Phase |
| :--- | :--- | :--- | :--- | :--- |
| US-01 | Developer (`app`) | Submit a managed or `vscode_submit` run linked to `ticket_ref` using server-verified identity. | `POST /v1/runs` derives `tenant_id`, `team`, `requester_id` from validated `Entra ID` JWT (ignores spoofing headers); `vscode_submit` requires non-empty patch; kill switch returns `403 BLOCKED_KILL_SWITCH`; writes `RUN_CREATED` to `audit_trail`. | Slice 1 |
| US-02 | Developer (`app`) | Track run lineage from `ticket_ref` through `bundle_sha256` and PR publication. | `GET /v1/runs/{run_id}` enforces `WHERE tenant_id = :jwt_tenant_id`; returns `run_id`, `trace_id`, `patch_sha256`, `report_sha256`, `bundle_sha256`, `published_commit_sha`, and PR URL. | Slice 1 |
| US-03 | Approver / Tech Lead | Approve or reject a run only with SoD and exact canonical digest match. | `POST /v1/runs/{run_id}/approve` returns `403 SOD_VIOLATION` if `approver_id == requester_id`; returns `409 STALE_DIGEST` if `expected_bundle_sha256 != runs.bundle_sha256`; rejection requires `rejection_reason`. | Slice 1 |
| US-04 | Publisher / GitHub App | Push `agent/*`, open PR, record `published_commit_sha`, and gate merges via required status check. | Mints short-lived token from Azure Key Vault private key; rejects publish on `bundle_sha256` mismatch (`409 STALE_DIGEST`); PR status check requires `HEAD == published_commit_sha` with no admin bypass. | Slice 1 |
| US-05 | Sandbox Supervisor | Attest sandbox test results directly to `control-plane` without worker mediation. | `POST /v1/attestations/sandbox` accepts supervisor-signed payload (`run_id`, `patch_sha256`, `report_sha256`, `exit_code`); rejects worker-originated tokens; computes canonical `bundle_sha256` server-side. | Slice 1 |
| US-06 | RSSI / Security | Prevent native shell execution on worker and block prompt injection in tool outputs. | Week 1 Spike (`SPK-01`–`SPK-05`) records `GO` or `CONDITIONAL_GO_MCP_GATEWAY`; guardrail exceptions halt fail-closed (`GUARDRAIL_FAIL_CLOSED`) with zero further model calls. | Week 1 / Slice 1 |
| US-07 | Platform Admin / SRE | Disable an agent in under 1 minute without redeploying ACA. | `POST /v1/admin/kill-switch` updates `agent_kill_switches`; blocks both `POST /v1/runs` and publisher dispatch immediately; logs actor and reason in `audit_trail`. | Slice 1 |
| US-08 | Compliance / BI | Enforce immutable WORM audit, hard cost caps, and multi-team governance before production. | Phase 2 enables single-writer WORM on Azure Immutable Blob, BI team isolation, `BUDGET_EXCEEDED` with zero model fallback, and blocking CI `evals/`. | Phase 2 |

---

## 2. Detailed Use Cases (Flows, Invariants & Failure Handling)

### UC-01: Managed Patch Run (`mode=managed`)

**Actors:** Developer (`app`), `control-plane`, `worker`, `mcp-gateway`, external sandbox supervisor, `sandbox` (ACA Jobs), Approver (`lead-1`), `publisher`, GitHub App.

**Preconditions:** Synthetic data only; `agent_kill_switches.is_enabled = true`; `SPK-03` satisfied.

**Nominal flow:**
1. `POST /v1/runs` creates run (`CREATED` → `RUNNING`) and emits `trace_id`.
2. `worker` invokes Copilot SDK with native shell disabled/redirected; all prompts, tool args, and tool results pass fail-closed `packages/guardrails` via `mcp-gateway`.
3. External supervisor runs prebuilt sandbox image (`network: disabled`, non-root), computes `report_sha256`, and calls `POST /v1/attestations/sandbox` directly to `control-plane`.
4. `control-plane` computes canonical JSON `bundle_sha256` and transitions run to `AWAITING_APPROVAL`.
5. `lead-1` approves with `expected_bundle_sha256` (`APPROVED`).
6. `publisher` pushes `agent/<run_id>`, opens PR, persists `published_commit_sha`, and posts/verifies the required GitHub App status check (`HEAD == published_commit_sha`).

**Failure paths:**
- Guardrail exception → `FAILED` (`GUARDRAIL_FAIL_CLOSED`).
- Sandbox `exit_code != 0` → `FAILED`.
- Budget cap reached → `BUDGET_EXCEEDED` (no fallback).

### UC-02: External IDE Submission (`mode=vscode_submit`)

**Boundary note:** Pre-IDE VS Code + Copilot prompts/edits are outside Agent Harness redaction.

**Flow:** Developer submits `ticket_ref`, `base_commit_sha`, `repo`, `target_branch`, and `submitted_patch`. Worker codegen is bypassed, but external sandbox attestation, canonical `bundle_sha256`, SoD approval, and `HEAD == published_commit_sha` remain mandatory.

### UC-03: TOCTOU / Digest Drift & Post-Approval Tampering

**Trigger:** Patch or report changes after `AWAITING_APPROVAL`, or a branch is amended after publisher records `published_commit_sha`.

**Invariant check:** `record_approval` and `record_publication` reject with `409 STALE_DIGEST`; PR status check transitions to failure (`HEAD_MISMATCH`).

### UC-04: Cross-Tenant Isolation & SoD Enforcement

**Triggers:** (a) `tenant-a` token requests `tenant-b` `run_id`; (b) `dev-1` approves their own run.

**Outcomes:** (a) Tenant-scoped lookup returns not-found (`404`) with zero data leakage; (b) `403 SOD_VIOLATION` + `SOD_VIOLATION` audit record (and DB `chk_approvals_sod` constraint).

---

## 3. Granular Engineering Tasks (Repo-Mapped)

| Area | Task ID | Deliverable / Path | Priority | Depends On |
| :--- | :--- | :--- | :--- | :--- |
| Contracts | TSK-01 | Lock `compute_bundle_sha256` canonical JSON + add key-order/mutation tests (`packages/contracts/`) | P0 | — |
| Guardrails | TSK-02 | Fail-closed PII redaction & prompt-injection hooks for 3 interception points (`packages/guardrails/`) | P0 | — |
| Spike | TSK-03 | Wire live Copilot SDK session in `sdk_stub.py`; execute `SPK-01`–`SPK-05`; output `spike_report.json` | P0 | TSK-02 |
| Auth | TSK-04 | Entra ID OIDC JWT/JWKS verifier deriving `tenant_id`, `team`, `requester_id`, `roles` (`services/control-plane/`) | P0 | — |
| DB & Repo | TSK-05 | Apply `schema.sql` & verify `Slice1Repository` (`chk_approvals_sod`, `FOR UPDATE`, audit log) | P0 | TSK-01 |
| Control API | TSK-06 | Endpoints: `POST /v1/runs`, `GET /v1/runs/{run_id}`, `POST /v1/attestations/sandbox`, `POST /v1/runs/{run_id}/approve`, `POST /v1/admin/kill-switch` | P0 | TSK-04, TSK-05 |
| Sandbox | TSK-07 | Prebuilt offline ACA Jobs image + external supervisor direct attestation client (`services/sandbox/ (external supervisor)`) | P0 | TSK-03 |
| Publisher | TSK-08 | Key Vault GitHub App JWT/installation token minting + `agent/*` push + PR creation + `published_commit_sha` | P0 | TSK-05 |
| PR Gate | TSK-09 | GitHub App required status check endpoint/webhook enforcing `HEAD == published_commit_sha` | P0 | TSK-08 |
| Portals | TSK-10 | Wire `AgentHarnessPortal.jsx` & `AgentHarnessAdminPortal.jsx` to control-plane APIs (remove mock mutations) | P1 | TSK-06 |
| Test Suite | TSK-11 | `tests/architecture/`, `tests/security/` (cross-tenant, 403, 409), `tests/e2e/`, and CI workflow | P0 | TSK-06–TSK-09 |

---

## 4. Detailed Build Plan (WBS, Cadence & Exit Gates)

### Pre-Kickoff (Day 0 — Client Blockers)
- Provision Entra ID app registration + app requester/approver groups + Managed Identities.
- Provision Azure Key Vault, ACR, ACA / ACA Jobs, and PostgreSQL Flexible Server in approved region.
- Configure GitHub App + `main` branch protection (no admin bypass, up-to-date branch) + written policy for normal human PRs.
- Confirm synthetic dataset and Law 25 / PIPEDA / OSFI / AMF residency posture.

### Week 1 — Hard Gate: Copilot SDK Spike (TSK-02, TSK-03)
- **D1–D2:** Auth, session isolation, `run_id`/`trace_id` correlation.
- **D3–D4:** Native shell disable/redirect (`SPK-03`) and 3-point fail-closed guardrails (`SPK-01`, `SPK-02`, `SPK-04`).
- **D5:** Publish `spike_report.json` → freeze `docs/02-architecture/system-architecture.md` on `GO` or `CONDITIONAL_GO_MCP_GATEWAY` (or halt on `NO_GO`).

### Weeks 2–3 — Control Plane, Contracts & Identity (TSK-01, TSK-04, TSK-05, TSK-06)
- Ship `packages/contracts` unit tests and PostgreSQL migration/repository checks.
- Enforce Entra ID JWT validation and cross-tenant fixture in `tests/security/`.
- Verify kill-switch toggle latency (< 1 min, zero redeploy).

### Weeks 4–5 — External Sandbox & Attestation (TSK-07, TSK-10)
- Validate prebuilt offline sandbox container (`network: disabled`, non-root) and supervisor-to-control-plane attestation.
- Automate `403 SOD_VIOLATION` and `409 STALE_DIGEST` integration tests; connect User & Admin portals.

### Weeks 6–7 — Publisher, PR Check & Demo Freeze (TSK-08, TSK-09, TSK-11)
- Run full end-to-end `ticket_ref` → `bundle_sha256` → `agent/*` PR → `HEAD == published_commit_sha` check.
- Rehearse the 12-minute DSI/RSSI demo with live `pytest` + portal evidence.

### Weeks 8–9 — Buffer & Pilot Readout
- Absorb client IAM/GitHub App turnaround delays; compare Slice 1 PR lead time against the Week 1 baseline.

### Phase 2 — Pre-Production Gate (Before Non-Synthetic / Production Data)
- Single-writer WORM on Azure Immutable Blob, BI team onboarding, Azure Service Bus + DLQ, `BUDGET_EXCEEDED` hard cap (zero fallback), blocking CI `evals/`, PostgreSQL PITR restore drill, and formal Copilot residency sign-off.
