# System Architecture — Agent Harness (`system-architecture.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/02-architecture/system-architecture.md` |
| **Status** | Advanced Draft — **freeze after Week 1 `Copilot SDK` Spike** |
| **Target Cloud** | Microsoft Azure (`ACA`, `ACA Jobs`, `PostgreSQL Flexible Server`, `Key Vault`, `Service Bus` in Phase 2, `Immutable Blob` in Phase 2) |
| **Regulatory Scope** | Insurance pilot (synthetic data only in Slice 1); confirm **Law 25**, **PIPEDA**, **OSFI**, **AMF** (`SOX` only if applicable) |

---

## 1. Split-Plane Service Topology

Agent Harness separates control, execution, sandboxing, tool mediation, and publication into five services:

1. **`control-plane`:** Validates `Microsoft Entra ID` `OIDC` tokens, enforces `tenant_id` isolation, evaluates the kill switch, verifies `SoD` (`approver_id != requester_id` → `403 SOD_VIOLATION`), computes canonical `bundle_sha256`, and owns the Slice 1 `audit_trail` writer (Phase 2 single-writer `WORM` on Azure Immutable Blob).
2. **`worker`:** Orchestrates `agent-dev-patch` using **`Copilot SDK`** by default (no silent fallback on `BUDGET_EXCEEDED`). Native shell execution is disabled or redirected to the sandbox supervisor per the Week 1 Spike verdict.
3. **`sandbox` + External Supervisor:** Runs untrusted test suites inside `ACA Jobs` on a **prebuilt image** with **network disabled**. An **external supervisor** outside the container captures raw output, binds `report_sha256` to `patch_sha256`, and submits the attestation **directly to `control-plane`**.
4. **`mcp-gateway`:** Enforces allowlisted external/internal tool calls and runs fail-closed `packages/guardrails` across model prompts, tool arguments, and **tool results** before re-injection.
5. **`publisher`:** Re-checks `bundle_sha256` (`409 STALE_DIGEST` on mismatch), mints short-lived **GitHub App** tokens using the private key in **`Azure Key Vault`**, pushes `agent/*`, records `published_commit_sha`, opens the PR, and drives the required PR status check (`HEAD == published_commit_sha`).

---

## 2. Shared Packages

* **`packages/contracts` (`agent_contracts`):** Pydantic models (`RunRecord`, `SandboxAttestation`, `ApprovalRecord`, `PublishRecord`) and canonical JSON digest helpers (`compute_bundle_sha256`).
* **`packages/guardrails` (`agent_guardrails`):** Fail-closed PII redaction and prompt-injection checks invoked at egress and tool-result boundaries.

---

## 3. Cryptographic Chain of Custody

* **Canonical `bundle_sha256`:** SHA-256 of deterministic UTF-8 JSON (`sort_keys=True`, compact separators) over `agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, and `target_branch`.
* **Anti-TOCTOU & Merge Gate:** Approvals bind to `bundle_sha256`; `publisher` records `published_commit_sha`; protected `main` requires the GitHub App status check confirming `HEAD == published_commit_sha` with **no admin bypass**.


---

## 4. Diagrams

### 4.1 Architecture Diagram (5-Service Split-Plane on Azure)

Shows the control plane, worker (Copilot SDK, no local shell), external sandbox supervisor attesting directly to control-plane, GitHub App short-lived tokens from Azure Key Vault, and the Phase 2 WORM boundary.

```mermaid
flowchart LR
    subgraph Client["Client & Pre-IDE Boundary"]
        UI["User & Admin Portals\n(Entra ID OIDC)"]
        VSC["VS Code + Copilot\n(Outside Redaction)"]
    end

    subgraph CP["Azure Container Apps — Control Plane"]
        API["control-plane\nAuth, Tenant Isolation,\nSoD, Kill Switch, bundle_sha256"]
        DB[("PostgreSQL\nruns, approvals,\nattestations, audit_trail")]
        KV["Azure Key Vault\nGitHub App Private Key"]
        WORM[("Azure Immutable Blob\nPhase 2 WORM Audit")]
    end

    subgraph Exec["Execution & Mediation"]
        WRK["worker\nCopilot SDK\nNo Local Shell"]
        MCP["mcp-gateway\nAllowlist + 3-Point\nFail-Closed Guardrails"]
        SUP["External Sandbox Supervisor\nAttests Direct to control-plane"]
        SBX["sandbox (ACA Jobs)\nPrebuilt Image\nNetwork Disabled"]
    end

    subgraph Pub["Publication"]
        PUB["publisher\nagent/* push,\npublished_commit_sha"]
        GH["GitHub App\nPR + Required Check\nHEAD == published_commit_sha"]
    end

    UI -->|"OIDC JWT"| API
    VSC -.->|"vscode_submit patch"| API
    API <--> DB
    API -.->|"Phase 2 single-writer"| WORM

    API --> WRK
    WRK <--> MCP
    WRK -->|"patch + job spec"| SUP
    SUP -->|"isolated run"| SBX
    SUP -->|"direct attestation\n(bypasses worker)"| API

    API --> PUB
    PUB -->|"short-lived token"| KV
    PUB -->|"push + PR + check"| GH
```

### 4.2 Sequence Diagram (End-to-End Run, Attestation, SoD/TOCTOU & PR Check)

Traces the happy path and the two hard failures (`403 SOD_VIOLATION` on self-approval and `409 STALE_DIGEST` on digest mismatch) before publishing `agent/*`.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer (app)
    participant CP as control-plane
    participant WRK as worker (Copilot SDK)
    participant MCP as mcp-gateway
    participant SUP as External Supervisor
    participant SBX as sandbox (network off)
    actor Lead as Approver (SoD)
    participant PUB as publisher
    participant GH as GitHub App

    Dev->>CP: POST /v1/runs (Entra ID OIDC, ticket_ref)
    CP->>CP: Check kill switch & derive tenant_id/requester_id
    CP->>WRK: Dispatch run_id
    WRK->>MCP: Tool call / result (3-point fail-closed guardrails)
    WRK->>SUP: Submit candidate patch
    SUP->>SBX: Execute tests (prebuilt image, no network)
    SBX-->>SUP: Raw stdout/stderr + exit_code
    SUP->>CP: Direct attestation (patch_sha256, report_sha256)
    CP->>CP: Compute canonical bundle_sha256 -> AWAITING_APPROVAL

    Dev->>CP: POST /v1/runs/{run_id}/approve (requester_id)
    CP-->>Dev: 403 SOD_VIOLATION

    Lead->>CP: POST /v1/runs/{run_id}/approve (stale bundle_sha256)
    CP-->>Lead: 409 STALE_DIGEST

    Lead->>CP: POST /v1/runs/{run_id}/approve (valid bundle_sha256)
    CP->>PUB: Dispatch approved run_id
    PUB->>CP: Fetch GitHub App token (Key Vault)
    PUB->>GH: Push agent/*, open PR, record published_commit_sha
    GH->>CP: Verify PR HEAD == published_commit_sha
    CP-->>GH: Required status check PASS
```

### 4.3 Package Diagram (Monorepo Boundaries)

Separates shared contracts and fail-closed guardrails from service entrypoints, spike verification, and test suites.

```mermaid
flowchart TB
    subgraph Packages["packages/"]
        CTR["agent_contracts\nmodels.py, digests.py"]
        GRD["agent_guardrails\nPII redaction, injection,\nfail-closed hooks"]
    end

    subgraph Services["services/"]
        S_CP["control_plane\ndb/schema.sql, repository.py,\nauth, approvals, kill switch"]
        S_WRK["worker\nCopilot SDK adapter"]
        S_SUP["sandbox (supervisor)\nexternal attestor"]
        S_MCP["mcp_gateway\nallowlist + egress"]
        S_PUB["publisher\nGitHub App + PR check"]
    end

    subgraph SpikesTests["spikes/ & tests/"]
        SPK["copilot_sdk_shell\nSPK-01..SPK-05 gate"]
        TST["tests/\narchitecture, security,\ncross-tenant, e2e"]
    end

    S_CP --> CTR
    S_CP --> GRD
    S_WRK --> CTR
    S_WRK --> GRD
    S_SUP --> CTR
    S_MCP --> CTR
    S_MCP --> GRD
    S_PUB --> CTR
    SPK --> GRD
    TST --> CTR
    TST --> S_CP
    TST --> S_PUB
```

### 4.4 Class Diagram (Core Contracts & Repository)

Matches the Pydantic models, canonical digest helper, and `Slice1Repository` invariants.

```mermaid
classDiagram
    class RunMode {
        <<enumeration>>
        MANAGED
        VSCODE_SUBMIT
    }

    class RunStatus {
        <<enumeration>>
        CREATED
        RUNNING
        TESTING_IN_SANDBOX
        AWAITING_APPROVAL
        APPROVED
        REJECTED
        PUBLISHED
        BUDGET_EXCEEDED
        BLOCKED_KILL_SWITCH
        FAILED
    }

    class RunRecord {
        +str run_id
        +str tenant_id
        +str team
        +str ticket_ref
        +str requester_id
        +RunMode mode
        +str agent_version
        +str repo
        +str target_branch
        +str base_commit_sha
        +RunStatus status
        +str patch_sha256
        +str report_sha256
        +str bundle_sha256
        +str published_commit_sha
        +int pr_number
    }

    class SandboxAttestation {
        +str run_id
        +str patch_sha256
        +str report_sha256
        +int exit_code
        +str supervisor_id
        +str supervisor_signature
        +datetime attested_at
    }

    class ApprovalRecord {
        +str approval_id
        +str run_id
        +str bundle_sha256
        +str requester_id
        +str approver_id
        +bool approved
        +str rejection_reason
    }

    class PublishRecord {
        +str run_id
        +str repo
        +str target_branch
        +str branch_name
        +str bundle_sha256
        +str published_commit_sha
        +int pr_number
        +str pr_url
    }

    class Slice1Repository {
        +is_agent_enabled(tenant_id, agent_name) bool
        +create_run(run, agent_name) RunRecord
        +record_sandbox_attestation(tenant_id, attestation) str
        +record_approval(tenant_id, run_id, approver_id, expected_bundle_sha256, approved) ApprovalRecord
        +record_publication(tenant_id, record, actor_id) None
    }

    RunRecord "1" --> "0..1" SandboxAttestation : attested by
    RunRecord "1" --> "0..*" ApprovalRecord : governed by
    RunRecord "1" --> "0..1" PublishRecord : published as
    Slice1Repository ..> RunRecord : persists
    Slice1Repository ..> SandboxAttestation : verifies
    Slice1Repository ..> ApprovalRecord : enforces SoD
    Slice1Repository ..> PublishRecord : binds SHA
```
