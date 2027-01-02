# Agent Harness Roadmap (`roadmap-v0-v1-v2.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/01-vision-and-product/roadmap-v0-v1-v2.md` |
| **Status** | Aligned with DSI / RSSI / Compliance review |
| **Reference Team** | 3–4 developers (client prerequisites ready on Day 1) |
| **Single Cloud Target** | Microsoft Azure (`Entra ID`, `PostgreSQL`, `Key Vault`, `Service Bus`, `Immutable Blob`) |
| **Regulatory Scope** | To be confirmed with client compliance: **Law 25**, **PIPEDA**, **OSFI** / **AMF** (`SOX` only if applicable) |

---

## Phase 0 — `Copilot SDK` Technical Spike (Week 1)

* **Objective:** Validate the default model adapter before committing the Slice 1 delivery schedule.
* **Key checks (`SPK-01`–`SPK-05`):**
  * Session isolation and authentication with ephemeral credentials.
  * 3-point interception: **model prompt egress**, **tool arguments**, and **tool results** before re-injection.
  * Fail-closed guardrails (`packages/guardrails`) on synthetic PII and prompt-injection fixtures.
  * Verification that the **`Copilot SDK` native shell can be disabled or redirected to the sandbox supervisor**.
  * End-to-end `run_id` / `trace_id` correlation.
* **Exit Gate:** Formal **Go / Conditional Go (`mcp-gateway` fallback) / No-Go** decision freezing `docs/02-architecture/system-architecture.md`.

---

## Phase 1 — Slice 1: First Vertical Slice (6–8 weeks post-spike: Weeks 2–7, up to 9)

* **Scope:** **1 team (`app`)**, **1 agent (`agent-dev-patch`)**, **synthetic data only** (no real policyholder PII).
* **End-to-end flow:** Ticket request (`ticket_ref`) → `worker` (`Copilot SDK`, no local shell) → isolated execution in **`sandbox` (`ACA Jobs`)** on a prebuilt image with network disabled → **external supervisor attestation** directly to `control-plane` → **`HITL` + `SoD` approval** (`approver_id != requester_id`) → **`publisher`** pushes `agent/*`, records **`published_commit_sha`**, and opens a **GitHub Pull Request**.
* **Mandatory Slice 1 Security & Integrity Controls:**
  * **Branch protection on `main`** (PR required, no direct push or `--force`) + **required PR status check** emitted exclusively by the **GitHub App** (no admin bypass, branch up to date with `main`). *Rule for normal human PRs to be agreed with the client before activation.*
  * **Short-lived GitHub tokens** via **GitHub App** (private key stored in **`Azure Key Vault`**).
  * **Managed Identities (`Entra ID`)** for inter-service authentication + server-side `OIDC` auth with a **cross-tenant test fixture** in `tests/security/`.
  * **Simple kill switch** checked before run creation and before PR publication (effective in **less than 1 minute**).
  * **Canonical JSON `bundle_sha256`** (`agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, `target_branch`) bound to `published_commit_sha` (`409 STALE_DIGEST` on mismatch).
  * **Simple audit log** in **Azure Database for PostgreSQL (Flexible Server)** for pilot traceability.

---

## Phase 2 — Pre-Production (Required Before Any Production Go-Live)

* **2nd team (`BI`)** and team/group lifecycle management via **`Microsoft Entra ID`** (including data retention and residency rules).
* **Copilot data residency sign-off:** Formal compliance approval (**Law 25 / PIPEDA / OSFI / AMF**) prior to processing any non-synthetic data.
* **Full approval lifecycle:** Notifications, expiration (`TTL`), cancellation, and mandatory rejection reason.
* **Immutable `WORM` audit:** Single-writer hash-chained audit stored in **`Azure Blob Storage` (Immutable Blob)** owned exclusively by `control-plane`.
* **Agent registry & blocking `evals/`:** Automated CI evaluation gate required before promoting an agent version to `active`.
* **Simple cost cap:** Hard run limit returning `BUDGET_EXCEEDED` (**zero automatic fallback** to another model).
* **Decoupled messaging & backups:** **`Azure Service Bus`** (idempotency, `DLQ`), PITR database backups, and tested restore runbook.

---

## Phase 3 — V2: Industrialization & Extended Governance

* **`LangGraph`** and chained multi-agent workflows (`func` → `arch` → `dev` → `UAT`).
* **Multi-team `FinOps`** budgets and chargeback (still with zero automatic model fallback).
* **`Playwright`** inside the sandbox, **multi-AZ HA**, and full **DRP**.
* **`BI` analytics workflow:** Read-only SQL, `Power BI` / `Fabric` modeling, and data quality checks.
* **Enterprise connectors:** `Jira`, `Azure Boards`, `SharePoint`, plus **`SPIFFE` / `mTLS`** inter-service hardening and **`SIEM`** reconciliation.
* **Portal governance:** Policy history/simulation, user feedback loop into `evals/`, and adoption/value KPIs.

---

## Phase 4 — V3: Scale & Optimization

* Additional orchestration adapters (e.g., `Microsoft Agent Framework`).
* Multi-domain expansion and continuous catalog optimization.

