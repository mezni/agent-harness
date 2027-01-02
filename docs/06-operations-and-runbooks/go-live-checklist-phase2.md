# Phase 2 Production Go-Live Checklist (`go-live-checklist-phase2.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/go-live-checklist-phase2.md` |
| **Status** | Mandatory gate prior to **any non-synthetic / production workload** |
| **Scope** | Transition from **Slice 1** (`app` team, synthetic data) to **Phase 2** (`app` + `BI`, production) |
| **Single Cloud Target** | Microsoft Azure (`Entra ID`, `ACA`, `ACA Jobs`, `PostgreSQL`, `Key Vault`, `Service Bus`, `Immutable Blob`) |

---

## 1. Compliance, Data Residency & Regulatory Sign-Off

* **Regulatory confirmation signed:** Written compliance approval confirming applicable obligations (**Law 25**, **PIPEDA**, **OSFI**, **AMF**; `SOX` only if applicable).
* **Copilot data residency approved:** Formal acceptance of GitHub Copilot prompt/context routing and contract tier **before** processing any non-synthetic data.
* **Retention & purge policy:** Retention windows defined for run metadata, patches, test reports, and audit records (aligned with legal/regulatory holds).
* **Normal human PR policy active:** Written, enforced rule for human-authored PRs coexisting with the required GitHub App status check (**zero unmonitored bypass**).

---

## 2. Security, Governance & Audit Readiness

* **Single-writer `WORM` audit enabled:** Hash-chained audit log writing exclusively from `control-plane` to **`Azure Blob Storage` (Immutable Blob)** with verified immutability policy.
* **Week 1 Spike closure:** Confirmed **`GO`** (or hardened **`CONDITIONAL_GO_MCP_GATEWAY`**) status—no agent-generated shell execution on `worker`.
* **GitHub & Key Vault hardening:** Short-lived GitHub App tokens with automated private key rotation in **`Azure Key Vault`**; branch protection on `main` verified (**no admin bypass**, branches up to date with `main`).
* **Full HITL & `SoD` approval lifecycle:** Notifications, `TTL` expiration, cancellation, mandatory rejection reason, `403 SOD_VIOLATION`, and `409 STALE_DIGEST` verified in staging.
* **Cross-tenant isolation verified:** Automated `tests/security/` suite passing across both `app` and `BI` team contexts using server-derived `Entra ID` claims.
* **Simple kill switch tested:** Agent disabled in **less than 1 minute** without redeployment (verified on both run creation and PR publication).
* **Hard cost cap (`FinOps`):** Per-run/team budget limit returning **`BUDGET_EXCEEDED`** with **zero silent fallback** to unauthorized models.

---

## 3. Infrastructure, Reliability & Operations

* **`Azure Service Bus` decoupled flow:** Async queues live with idempotency keys and configured Dead-Letter Queue (`DLQ`) alerting.
* **Database backups & restore drill:** **`Azure Database for PostgreSQL` (Flexible Server)** PITR backups enabled; at least **one full restore runbook drill** completed and timed.
* **Sandbox hardening:** Prebuilt `ACA Jobs` image rebuilt and scanned for vulnerabilities; **network disabled**, non-root execution, CPU/RAM quotas enforced.
* **Observability & alerting:** `OpenTelemetry` traces correlating `run_id` / `trace_id` across all 5 services, with alerts on guardrail fail-closed spikes, `DLQ` depth, `403`/`409` anomalies, and kill-switch events.

---

## 4. Blocking Evaluation Gate (`evals/`)

* **CI promotion gate active:** No agent version can transition to `active` in production without passing automated `evals/` (correctness, PII redaction, prompt-injection blocking on tool results, and regression suite).
* **Sign-off owners:**

| Role | Verification | Sign-Off |
| :--- | :--- | :---: |
| **RSSI / Security Lead** | `WORM`, `SoD`, `TOCTOU`, sandbox isolation, Key Vault rotation, `evals/` | `[ ] Pending` |
| **Compliance / Privacy Officer** | Law 25 / PIPEDA / OSFI / AMF & Copilot residency approval | `[ ] Pending` |
| **Cloud / SRE Lead** | `ACA`, `Service Bus` + `DLQ`, PostgreSQL PITR restore drill, monitoring | `[ ] Pending` |
| **Product / Engineering Lead** | `app` + `BI` readiness, normal human PR policy, kill-switch drill | `[ ] Pending` |

