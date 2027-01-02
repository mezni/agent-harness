# API Contract Specification — Agent Harness (`api-contract-spec.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/04-specs-and-workflows/api-contract-spec.md` |
| **Scope** | Slice 1 (`app` team, `agent-dev-patch`, synthetic data only) |
| **Auth Model** | Server-validated `Microsoft Entra ID` `OIDC` JWT (`tenant_id`, `team`, `requester_id`, `roles`); supervisor mTLS/Managed Identity; GitHub App webhook HMAC |
| **Error Format** | Canonical JSON error envelope (`code`, `message`, `trace_id`, `details`) |

---

## 1. Global Headers & Error Envelope

### Request Headers
* `Authorization: Bearer <entra_oidc_jwt>` — Required on all client/portal/admin endpoints. Client-supplied `X-Tenant-Id` or `X-User-Id` headers are ignored/rejected.
* `X-Trace-Id: <uuid>` — Optional caller trace ID; server generates one if omitted and echoes it in responses.
* `Idempotency-Key: <string>` — Required on mutating endpoints (`POST /v1/runs`, `POST /v1/attestations/sandbox`, `POST /v1/runs/{run_id}/approve`, `POST /v1/runs/{run_id}/publish`).

### Canonical Error Envelope
```json
{
  "code": "SOD_VIOLATION",
  "message": "Approver must be different from requester.",
  "trace_id": "trc_01J9Z8K7M6N5P4Q3R2S1",
  "details": {
    "run_id": "run_01J9Z8K7",
    "requester_id": "oid-dev-1",
    "approver_id": "oid-dev-1"
  }
}
```

### Standard Status Codes

| Status | Code | Meaning |
| :--- | :--- | :--- |
| 400 | `INVALID_REQUEST` | Schema violation or missing `submitted_patch` in `vscode_submit` mode |
| 401 | `UNAUTHENTICATED` | Missing, expired, or invalid Entra ID JWT / signature |
| 403 | `SOD_VIOLATION` | Self-approval (`approver_id == requester_id`) |
| 403 | `BLOCKED_KILL_SWITCH` | Agent disabled for (`tenant_id`, `agent_name`) |
| 403 | `FORBIDDEN_ROLE` | Caller lacks required role/group (requester, approver, admin, supervisor) |
| 404 | `RUN_NOT_FOUND` | Unknown `run_id` or outside caller's `tenant_id` (cross-tenant isolation) |
| 409 | `STALE_DIGEST` | `bundle_sha256` mismatch during approval or publication |
| 422 | `GUARDRAIL_FAIL_CLOSED` | PII/prompt-injection block or guardrail execution failure |
| 429 | `BUDGET_EXCEEDED` | Hard cost cap reached (zero automatic model fallback) |

---

## 2. Control Plane Endpoints (`control-plane`)

### 2.1 Create Run — `POST /v1/runs`

Creates a Slice 1 run (`managed` or `vscode_submit`) after checking the kill switch and deriving caller identity from OIDC.

**Request Body**
```json
{
  "ticket_ref": "APP-42",
  "mode": "managed",
  "agent_name": "agent-dev-patch",
  "agent_version": "0.1.0",
  "repo": "org/insurance-app",
  "target_branch": "main",
  "base_commit_sha": "8f3a1c2d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b",
  "submitted_patch": null
}
```

**Response (201 Created)**
```json
{
  "run_id": "run_01J9Z8K7",
  "tenant_id": "tid-ins-001",
  "team": "app",
  "requester_id": "oid-dev-1",
  "mode": "managed",
  "status": "RUNNING",
  "trace_id": "trc_01J9Z8K7M6N5P4Q3R2S1"
}
```

### 2.2 Get Run Lineage — `GET /v1/runs/{run_id}`

Returns tenant-scoped run metadata, digests, and publication binding.

**Response (200 OK)**
```json
{
  "run_id": "run_01J9Z8K7",
  "tenant_id": "tid-ins-001",
  "team": "app",
  "ticket_ref": "APP-42",
  "status": "AWAITING_APPROVAL",
  "agent_version": "0.1.0",
  "repo": "org/insurance-app",
  "target_branch": "main",
  "base_commit_sha": "8f3a1c2d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b",
  "patch_sha256": "sha256-hex-patch",
  "report_sha256": "sha256-hex-report",
  "bundle_sha256": "sha256-hex-canonical-bundle",
  "published_commit_sha": null,
  "pr_number": null,
  "pr_url": null
}
```

### 2.3 External Sandbox Attestation — `POST /v1/attestations/sandbox`

Called directly by the external sandbox supervisor (never proxied through `worker`). Computes canonical JSON `bundle_sha256` over `agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, and `target_branch`.

**Auth:** Supervisor Managed Identity / signed attestation token (`role=supervisor`).

**Request Body**
```json
{
  "tenant_id": "tid-ins-001",
  "run_id": "run_01J9Z8K7",
  "patch_sha256": "sha256-hex-patch",
  "report_sha256": "sha256-hex-report",
  "exit_code": 0,
  "supervisor_id": "sup-aca-job-01",
  "supervisor_signature": "base64-sig",
  "attested_at": "2027-01-01T12:00:00Z"
}
```

**Response (200 OK)**
```json
{
  "run_id": "run_01J9Z8K7",
  "bundle_sha256": "sha256-hex-canonical-bundle",
  "status": "AWAITING_APPROVAL"
}
```

### 2.4 Approve or Reject Run (SoD + CAS) — `POST /v1/runs/{run_id}/approve`

Enforces `approver_id != requester_id` (`403 SOD_VIOLATION`) and `expected_bundle_sha256 == runs.bundle_sha256` (`409 STALE_DIGEST`).

**Auth:** Entra ID user in approver group.

**Request Body**
```json
{
  "expected_bundle_sha256": "sha256-hex-canonical-bundle",
  "approved": true,
  "rejection_reason": null
}
```

**Response (200 OK)**
```json
{
  "approval_id": "apr_9a8b7c6d5e4f",
  "run_id": "run_01J9Z8K7",
  "bundle_sha256": "sha256-hex-canonical-bundle",
  "approved": true,
  "status": "APPROVED"
}
```

### 2.5 Kill Switch Toggle — `POST /v1/admin/kill-switch`

Disables or re-enables an agent in less than 1 minute without redeploying ACA.

**Auth:** Entra ID platform admin role.

**Request Body**
```json
{
  "agent_name": "agent-dev-patch",
  "is_enabled": false,
  "reason": "Incident drill / suspected tool-result injection"
}
```

**Response (200 OK)**
```json
{
  "tenant_id": "tid-ins-001",
  "agent_name": "agent-dev-patch",
  "is_enabled": false,
  "updated_by": "oid-admin-1"
}
```

---

## 3. Publisher & GitHub App Endpoints (`publisher`)

### 3.1 Publish Approved Bundle — `POST /v1/runs/{run_id}/publish`

Re-verifies `APPROVED` status, kill switch, and `bundle_sha256` (`409 STALE_DIGEST` on drift); mints a short-lived GitHub App token from Azure Key Vault; pushes `agent/<run_id>`; opens the PR; records `published_commit_sha`; and triggers the required status check.

**Response (200 OK)**
```json
{
  "run_id": "run_01J9Z8K7",
  "repo": "org/insurance-app",
  "branch_name": "agent/run_01J9Z8K7",
  "bundle_sha256": "sha256-hex-canonical-bundle",
  "published_commit_sha": "c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0",
  "pr_number": 108,
  "pr_url": "https://github.com/org/insurance-app/pull/108",
  "status": "PUBLISHED"
}
```

### 3.2 PR Integrity Check Webhook — `POST /v1/webhooks/github/pr-check`

Verifies `X-Hub-Signature-256`, checks PR `head.sha == runs.published_commit_sha`, confirms an active `APPROVED` record for that `bundle_sha256`, and posts the required GitHub Check Run (`conclusion: "success"` or `"failure"`).

**Request Body (subset)**
```json
{
  "action": "opened",
  "repository": { "full_name": "org/insurance-app" },
  "pull_request": {
    "number": 108,
    "head": { "sha": "c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0", "ref": "agent/run_01J9Z8K7" },
    "base": { "ref": "main" }
  }
}
```

**Response (200 OK)**
```json
{
  "pr_number": 108,
  "head_sha": "c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0",
  "expected_sha": "c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0",
  "conclusion": "success",
  "reason": "HEAD_MATCHES_PUBLISHED_COMMIT"
}
```

---

## 4. OpenAPI / Contract Notes

- **Pre-IDE boundary:** `POST /v1/runs` with `mode="vscode_submit"` documents that pre-IDE Copilot exchanges occurred outside Agent Harness.
- **Idempotency:** Mutating endpoints must be safe to retry with the same `Idempotency-Key` and request body; conflicting replay with a different body returns `409`.
- **Tenant isolation:** `GET /v1/runs/{run_id}` and all tenant-scoped reads return `404 RUN_NOT_FOUND` when the resource exists outside the caller's `tenant_id` (no existence leak).
- **Phase 2 extension:** Add `GET /v1/audit/worm-proofs/{run_id}` once single-writer WORM archival on Azure Immutable Blob is active.
