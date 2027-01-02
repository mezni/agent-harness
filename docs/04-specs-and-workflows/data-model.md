# Data Model Specification — Agent Harness (`data-model.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/04-specs-and-workflows/data-model.md` |
| **Scope** | Slice 1 (`app` team, `agent-dev-patch`, synthetic data only) + Phase 2 `WORM` transition |
| **Primary Store** | Azure Database for PostgreSQL (Flexible Server) |
| **Phase 2 Archival** | Azure Blob Storage (Immutable / `WORM`, single-writer `control-plane`) |

---

## 1. Entity-Relationship Overview

```mermaid
erDiagram
    TENANT_KILL_SWITCHES {
        text tenant_id PK
        text agent_name PK
        boolean is_enabled
        text reason
        text updated_by
        timestamptz updated_at
    }

    RUNS {
        text run_id PK
        text tenant_id
        text team
        text ticket_ref
        text requester_id
        text mode
        text agent_name
        text agent_version
        text repo
        text target_branch
        text base_commit_sha
        text status
        text patch_sha256
        text report_sha256
        text bundle_sha256
        text published_commit_sha
        int pr_number
        text pr_url
        timestamptz created_at
        timestamptz updated_at
    }

    SANDBOX_ATTESTATIONS {
        text run_id PK,FK
        text patch_sha256
        text report_sha256
        int exit_code
        text supervisor_id
        text supervisor_signature
        timestamptz attested_at
    }

    APPROVALS {
        text approval_id PK
        text run_id FK
        text tenant_id
        text bundle_sha256
        text requester_id
        text approver_id
        boolean approved
        text rejection_reason
        timestamptz decided_at
    }

    AUDIT_TRAIL {
        bigserial event_id PK
        text tenant_id
        text run_id
        text actor_id
        text event_type
        jsonb payload_json
        timestamptz created_at
    }

    RUNS ||--o| SANDBOX_ATTESTATIONS : "attested by (external supervisor)"
    RUNS ||--o{ APPROVALS : "governed by (SoD + CAS)"
    RUNS ||--o{ AUDIT_TRAIL : "traces"
```

## 2. Canonical Digest & Chain-of-Custody Model

### 2.1 `bundle_sha256` (Canonical JSON)

Computed server-side after external sandbox attestation using deterministic UTF-8 JSON (`sort_keys=True`, compact separators (`","`, `":"`)):

| Field | Type | Role in Chain of Custody |
| :--- | :--- | :--- |
| `agent_version` | string | Pins the agent build that produced or governed the run |
| `base_commit_sha` | string | Pins the repository baseline commit |
| `patch_sha256` | string | SHA-256 of the candidate or `vscode_submit` patch |
| `repo` | string | Repository identifier (`org/repo`) |
| `report_sha256` | string | SHA-256 of raw test output attested by the external supervisor |
| `run_id` | string | Prevents replay across runs |
| `target_branch` | string | Prevents cross-branch target drift |

### 2.2 `published_commit_sha` (PR Integrity Binding)

Recorded by `publisher` after pushing `agent/<run_id>` and opening the GitHub PR. The required GitHub App status check compares PR `head.sha == runs.published_commit_sha` before allowing merge.

## 3. Core Entities & Invariants

| Entity | Partition / Scope Key | Key Constraints & Invariants |
| :--- | :--- | :--- |
| `agent_kill_switches` | (`tenant_id`, `agent_name`) | Checked before `POST /v1/runs` and before publisher dispatch; effective in < 1 min without redeploy. |
| `runs` | `tenant_id` (query-enforced) | State machine enforced via `status` check; `mode` in (`'managed'`, `'vscode_submit'`). |
| `sandbox_attestations` | `run_id` (FK → `runs`) | Written exclusively by the external sandbox supervisor (never via `worker`). |
| `approvals` | `run_id`, `tenant_id` | `CHECK (approver_id <> requester_id)` enforces SoD at DB level (`403 SOD_VIOLATION` at API). |
| `audit_trail` | `tenant_id`, `run_id` | Slice 1 pilot log (single writer `control-plane`). Phase 2 adds hash-chained `WORM` export to Azure Immutable Blob. |

## 4. Data Classification & Phase 2 Evolution

- **Slice 1 (`app` team):** Synthetic data only; pre-IDE VS Code + Copilot exchanges are outside platform storage/redaction.
- **Phase 2 (`app` + `BI`):** Add `worm_object_uri` / `chain_hash` proof references on `audit_trail` exports, enforce **Law 25 / PIPEDA / OSFI / AMF** retention/purge policies, and confirm Copilot residency prior to non-synthetic data.
