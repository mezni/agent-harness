# Agent Harness Constitution

This constitution defines the non-negotiable invariants for Agent Harness. Any code, configuration, workflow, or operational decision that conflicts with these rules is invalid unless this constitution is explicitly amended.

## 1. Scope and Data Boundary

- **Slice 1 scope is fixed:** 1 team (`app`), 1 agent (`agent-dev-patch`), synthetic data only.
- **No production or real policyholder PII** may be processed, stored, prompted, logged, or exported until Phase 2 pre-production gates are passed.
- **Pre-IDE boundary is explicit:** VS Code/Copilot prompts and edits outside the platform are not governed by Agent Harness until submitted via `POST /v1/runs` (`mode=vscode_submit`).

## 2. Identity, Tenancy, and Authorization

- **Server-derived identity only.** `tenant_id`, `team`, `requester_id`, and roles are derived from validated `Entra ID` OIDC/JWT claims. Client-supplied identity headers/fields are never trusted.
- **Tenant isolation is mandatory.** Every read/write is scoped by `tenant_id`; cross-tenant access must fail closed (no existence leak; return not-found for out-of-tenant resources).
- **Least privilege by default.** Services use `Entra ID` Managed Identities; humans use role/group membership; no shared static credentials.

## 3. Execution and Safety Boundaries

- **Split-plane architecture is mandatory:** `control-plane`, `worker`, `sandbox` + external supervisor, `mcp-gateway`, and `publisher` have isolated responsibilities.
- **Worker has no local shell authority.** `Copilot SDK` native shell execution is disabled or redirected to the sandbox supervisor per the Week 1 Spike verdict; no silent fallback.
- **Sandbox is untrusted.** Test execution runs on a prebuilt image, non-root, with network disabled (ACA Jobs). Raw outputs are captured outside the container.
- **External attestation is authoritative.** The sandbox supervisor attests directly to `control-plane` (`POST /v1/attestations/sandbox`); worker-originated or worker-mediated attestation is not trusted.
- **Fail-closed guardrails.** PII/prompt-injection checks run at model-prompt egress, tool arguments, and tool results before re-injection. A guardrail error halts the run (`GUARDRAIL_FAIL_CLOSED`) with zero further model calls.

## 4. Integrity and Approval Invariants

- **Canonical digest is the source of truth.** `bundle_sha256` is SHA-256 over deterministic canonical JSON (`sort_keys=True`, compact separators, UTF-8) containing exactly: `agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, `target_branch`.
- **No TOCTOU publish.** Approval and publication must bind to the exact `bundle_sha256`; any mismatch returns `409 STALE_DIGEST` and blocks the action.
- **Separation of duties is enforced.** A requester cannot approve their own run (`approver_id != requester_id`); violations return `403 SOD_VIOLATION` and are audited.
- **Human approval is required before publish.** No autonomous merge/publish path to protected branches.

## 5. Publication and Source Control Controls

- **Agent changes publish only to `agent/*` branches** via `publisher` using short-lived GitHub App installation tokens.
- **GitHub App private keys live only in Azure Key Vault** (or equivalent approved secret store); no long-lived PATs for agent publishing.
- **Protected `main` is mandatory.** PR required, no direct push, no force-push, branch up to date, required status check emitted by the GitHub App with no admin bypass.
- **Merge gate is cryptographic.** The required PR check passes only when PR `HEAD == published_commit_sha` recorded by `control-plane`/`publisher` for the approved `bundle_sha256`.
- **Normal human PR policy must be explicitly agreed** before enabling the global required check.

## 6. Operations, Audit, and Cost Controls

- **Kill switch is immediate and authoritative.** Disabling an agent blocks new runs and publication without redeploy; target effectiveness is under 1 minute. Actions are audited.
- **Audit every security-relevant action.** Run creation, attestation, approval/rejection, kill-switch changes, publish attempts, and failures are recorded with actor, tenant, timestamp, and reason.
- **No silent model fallback.** Budget/cap exhaustion returns `BUDGET_EXCEEDED` and stops; the system never silently switches to an unapproved model.
- **Determinism over convenience.** Idempotent handlers, explicit state transitions, and recorded evidence are preferred over implicit retries or manual side channels.

## 7. Delivery Gates

- **Week 1 Spike is a hard gate.** Do not freeze architecture or start production Slice 1 rollout until `SPK-01`–`SPK-05` evidence records `GO` or `CONDITIONAL_GO_MCP_GATEWAY`. `NO_GO` halts the default-adapter path.
- **Phase 2 is required before production/non-synthetic data.** Mandatory controls include single-writer WORM audit on Azure Immutable Blob, BI team isolation, Service Bus + DLQ, hard cost cap (`BUDGET_EXCEEDED`), blocking CI `evals/`, PostgreSQL PITR restore drill, and formal Law 25/PIPEDA/OSFI/AMF (and Copilot residency) sign-off.
- **Evidence is required.** Build/operational readiness is demonstrated by the acceptance matrix (`docs/04-specs-and-workflows/acceptance-matrix.md`) and the Phase 2 checklist (`docs/06-operations-and-runbooks/go-live-checklist-phase2.md`).

## 8. Amendment Rule

Amend this constitution only by an explicit, reviewed change that states:

1. the invariant being changed,
2. the risk and compensating control,
3. the approving owner (engineering + security/compliance as applicable), and
4. the effective phase/date.

Emergency operational overrides (e.g., kill switch) do not amend this constitution; they are audited control actions.