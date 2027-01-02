# Architecture Decision Record (ADR) Log — Agent Harness

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/02-architecture/adr-log.md` |
| **Status** | Slice 1 Baseline (re-verify `ADR-003` after Week 1 `Copilot SDK` Spike) |
| **Scope** | Insurance pilot (synthetic data only in Slice 1) → Phase 2 production |

---

## Summary Index

| ID | Decision Title | Status | Gate / Phase |
| :--- | :--- | :---: | :---: |
| **ADR-001** | 5-Service Split-Plane on Azure Container Apps | Accepted | Slice 1 |
| **ADR-002** | Declarative `AgentSpec` & Central Control Plane | Accepted | Slice 1 |
| **ADR-003** | `Copilot SDK` Worker & Week 1 Go/No-Go Spike | Conditional | Week 1 Gate |
| **ADR-004** | External Sandbox Supervisor Direct Attestation | Accepted | Slice 1 |
| **ADR-005** | Canonical JSON `bundle_sha256` & Anti-TOCTOU CAS | Accepted | Slice 1 |
| **ADR-006** | `Microsoft Entra ID` `OIDC` & Server-Derived Isolation | Accepted | Slice 1 |
| **ADR-007** | GitHub App PR Integrity Check (`HEAD == published_commit_sha`) | Accepted | Slice 1 |
| **ADR-008** | 3-Point Fail-Closed Guardrails & Kill Switch (`< 1 min`) | Accepted | Slice 1 |
| **ADR-009** | Single-Writer `WORM` Audit & Hard FinOps Budget Cap | Deferred (Required) | Phase 2 Gate |

---

## Decision Records

### ADR-001: 5-Service Split-Plane on Azure Container Apps
* **Context:** Combining orchestration, tool access, untrusted test execution, and GitHub publishing in one process expands the blast radius.
* **Decision:** Split into `control-plane`, `worker`, `mcp-gateway`, `sandbox supervisor`, and `publisher` on **Azure Container Apps (`ACA`)** and **`ACA Jobs`**.
* **Consequences:** Independent least-privilege Managed Identities and blast-radius containment; adds minor inter-service latency and OTel correlation overhead (`run_id` / `trace_id`).

### ADR-002: Declarative `AgentSpec` & Central Control Plane
* **Context:** Custom per-team agent code drifts from security and governance invariants.
* **Decision:** Teams register declarative agent configurations (`agent-dev-patch` first) governed by `control-plane`; frameworks are treated as non-authorities.
* **Consequences:** Uniform enforcement of `SoD`, kill switch, and auditability across `app` (Slice 1) and `BI` (Phase 2).

### ADR-003: `Copilot SDK` Worker & Week 1 Go/No-Go Spike
* **Context:** Production `worker` logic cannot depend on unverified SDK shell-execution or tool-interception behavior.
* **Decision:** Default to **`Copilot SDK`** inside `worker` with zero automatic model fallback. Require **Week 1 Spike (`SPK-01`–`SPK-05`)** to record `GO` or `CONDITIONAL_GO_MCP_GATEWAY` before freezing `system-architecture.md`.
* **Consequences:** If native shell cannot be disabled or redirected (`SPK-03`), halt (`NO_GO`) and redesign before Slice 1 build-out.

### ADR-004: External Sandbox Supervisor Direct Attestation
* **Context:** Letting `worker` relay test results allows compromised model output to forge passing reports.
* **Decision:** Execute untrusted tests inside an offline **`ACA Jobs` prebuilt image** (`network: disabled`, non-root). An external **`sandbox supervisor`** captures raw output and submits signed attestations **directly to `control-plane`**, bypassing `worker`.
* **Consequences:** Removes `worker` from the test-integrity trust path; requires supervisor-only auth on `POST /v1/attestations/sandbox`.

### ADR-005: Canonical JSON `bundle_sha256` & Anti-TOCTOU CAS
* **Context:** Approval must bind deterministically to the exact patch, report, and target metadata.
* **Decision:** Compute `bundle_sha256` as SHA-256 of deterministic UTF-8 JSON (`sort_keys=True`, compact separators) over `agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, and `target_branch`. Enforce compare-and-swap on approval and publish (`409 STALE_DIGEST`).
* **Consequences:** Prevents post-approval tampering and eliminates cross-run/cross-branch replay.

### ADR-006: `Microsoft Entra ID` `OIDC` & Server-Derived Isolation
* **Context:** Client-supplied identity headers (`X-Tenant-Id`, `X-User-Id`) are trivially spoofed.
* **Decision:** Derive `tenant_id`, `team`, `requester_id`, and roles exclusively from validated **`Entra ID` `OIDC` JWTs**. Enforce `tenant_id` on every DB query (`404 RUN_NOT_FOUND` cross-tenant) and `SoD` both at API (`403 SOD_VIOLATION`) and DB (`CHECK (approver_id <> requester_id)`).
* **Consequences:** Eliminates spoofing and self-approval across portals and APIs.

### ADR-007: GitHub App PR Integrity Check (`HEAD == published_commit_sha`)
* **Context:** A branch pushed by `publisher` could be amended before merge.
* **Decision:** Store the GitHub App private key in **`Azure Key Vault`**, mint short-lived tokens, push `agent/*`, record `published_commit_sha`, and require a GitHub App status check confirming **`head.sha == published_commit_sha`** with **no admin bypass** on `main`.
* **Consequences:** Requires a written policy before production explaining how normal human PRs coexist with the required check without creating an unmonitored bypass.

### ADR-008: 3-Point Fail-Closed Guardrails & Kill Switch (`< 1 min`)
* **Context:** Prompt injection in tool results and runtime incidents require deterministic containment outside the model.
* **Decision:** Apply fail-closed `packages/guardrails` at **egress**, **tool arguments**, and **tool results**. Maintain `(tenant_id, agent_name)` kill switches in PostgreSQL checked on both `POST /v1/runs` and `publisher` dispatch.
* **Consequences:** Any guardrail exception halts the run (`GUARDRAIL_FAIL_CLOSED`); emergency disablement takes **less than 1 minute** without redeploying `ACA`.

### ADR-009: Single-Writer `WORM` Audit & Hard FinOps Budget Cap
* **Context:** Slice 1 uses synthetic data only; insurance production (**Law 25**, **PIPEDA**, **OSFI**, **AMF**) requires immutable evidence and cost containment.
* **Decision:** Keep Slice 1 on PostgreSQL `audit_trail` (single writer `control-plane`). Require **Phase 2** activation of hash-chained **`WORM`** archival on **Azure Immutable Blob**, **`Azure Service Bus` + `DLQ`**, blocking CI `evals/`, and hard `BUDGET_EXCEEDED` stops (zero automatic fallback) before any non-synthetic data.
* **Consequences:** Clear, auditable separation between pilot velocity and production compliance.
