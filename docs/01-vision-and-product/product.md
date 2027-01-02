# Product — Agent Harness (`product.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/01-vision-and-product/product.md` |
| **Status** | Ready for DSI / RSSI / Compliance review |
| **Target Industry** | Insurance (regulatory scope to confirm with compliance: **Law 25**, **PIPEDA**, **OSFI** / **AMF** expectations; `SOX` only if applicable) |
| **Single Cloud Target** | Microsoft Azure (`Entra ID`, `PostgreSQL`, `Key Vault`, `Service Bus`, `Immutable Blob`) |

---

## 1. Client Problem Statement

Engineering teams want to use AI agents to speed up bug fixes, test authoring, and software delivery. Without a centralized control plane, that adoption introduces four concrete risks:

1. **Change-control bypass:** AI-generated code can reach production without independent human approval or cryptographic proof that test results match the approved diff.
2. **Sensitive data leakage:** Confidential or personal data can flow to external models or tools without egress filtering or traceability.
3. **Permission and cost drift:** Agents can attempt out-of-scope actions or consume model budgets with no deterministic stop.
4. **Auditability gaps:** When compliance or security asks for evidence, teams cannot reliably link the originating ticket, agent run, test report, human approval, and pull request.

---

## 2. Value Proposition

**Agent Harness** is a **Zero-Trust control plane** for enterprise AI agents. It governs execution and code publication without letting the model decide its own permissions:

* **Deterministic governance outside the model:** Server-derived identity (`Entra ID`), *Default Deny*, Segregation of Duties (`SoD`), and anti-TOCTOU cryptographic binding (`bundle_sha256` over canonical JSON).
* **Swappable model engine (no silent fallback):** **`Copilot SDK`** is the default adapter. `Ollama` and `Azure OpenAI` are enabled only with explicit client authorization. When a budget cap is reached, the run stops with `BUDGET_EXCEEDED` (**zero automatic fallback**).
* **Explicit `VS Code` Copilot boundary:** Pre-IDE exchanges happen outside the platform and are not redacted by Agent Harness. Branch protection on `main` blocks direct pushes, **but is not sufficient alone**: a **required status check** emitted exclusively by the platform's GitHub App must verify that a valid approval covers the exact PR `HEAD` commit (with no admin bypass).
* **External test attestation:** An environment running untrusted code must never sign its own report. An **external sandbox supervisor** outside the container captures raw outputs and attests the report directly to the `control-plane` without passing through the `worker`.

*(Service decomposition, data flows, and shared packages are detailed in `docs/02-architecture/system-architecture.md`.)*

---

## 3. Personas & Use Cases

| Persona | Primary Usage | Phase |
| :--- | :--- | :---: |
| **Developer (`app`)** | Submits a request tied to a `ticket_ref`, tracks the run, receives a verified GitHub PR on `agent/*`. | **Slice 1** |
| **Approver / Tech Lead** | Reviews the diff and external test attestation (`bundle_sha256`), approves or rejects (`SoD: approver != requester`). | **Slice 1** |
| **RSSI / Audit / Compliance** | Reviews evidence chains and `403`/`409` denials in Slice 1; verifies **`WORM`** immutability starting in **Phase 2**. | **Slice 1 → Phase 2** |
| **Platform Admin / SRE** | Enables/disables an agent (*kill switch*), manages teams, policies, retention, and alerts. | **Slice 1 → V2** |
| **BI Analyst** | Read-only SQL queries, Power BI / Fabric modeling, data quality checks. | **V2** |

---

## 4. Slice 1 Success Criteria

| Metric | Baseline | Slice 1 Target |
| :--- | :--- | :--- |
| **Complete evidence chain** (`ticket_ref` → `run_id` → test attestation → `bundle_sha256` → `PR`) | Captured from a sample of `app` tickets before kickoff | **100%** of platform-generated PRs |
| **`SoD` / `TOCTOU` / `main` bypass attempts** | Manual or absent | **0%** bypass rate in security tests (`403`/`409`/PR check rejection) |
| **Median lead time (ticket → review-ready PR)** | Current `app` team median (measured in Week 1) | Measurable reduction agreed after Week 1 baseline |
| **Emergency stop (*kill switch*)** | N/A | Agent disabled in **less than 1 minute** without redeployment |

---

## 5. Day 1 Prerequisites

* **GitHub & licenses:** Active **GitHub Copilot** licenses, designated pilot org/repo, permissions to create a **GitHub App**, and branch protection rules on `main` + required PR status check (including an agreed rule for normal human PRs).
* **Identity:** **Microsoft Entra ID** app registration permissions for `OIDC` and `app` team groups.
* **Azure infrastructure:** Available Azure subscription (target region confirmed for data residency) with **`Azure Key Vault`** provisioned.
* **MCP & compliance:** Initial allowlist of approved tools/domains, regulatory confirmation (**Law 25**, **PIPEDA**, **OSFI**, **AMF**, or `SOX`), and a **synthetic dataset** ready for Slice 1.

---

## 6. Phased Delivery & Roadmap Summary

* **Phase 0 — `Copilot SDK` Spike (Week 1):** Auth, 3-point interception (model input, tool args, **tool results**), native shell disable/redirect verification, tracing (**Go / No-Go gate**).
* **Phase 1 — Slice 1 (6–8 weeks post-spike: Weeks 2–7, up to 9):** 1 team (`app`), 1 agent (`agent-dev-patch`), **synthetic data only**, cross-tenant test fixture, `Entra ID`, GitHub App + `Key Vault` short-lived tokens, simple kill switch, external sandbox attestation, canonical `bundle_sha256`, PR creation + `published_commit_sha` check, simple DB audit.
* **Phase 2 — Pre-Production (Before Go-Live):** 2nd team (`BI`), team management (`Entra ID`), full approval lifecycle (notifications, TTL, cancellation, rejection reason), single-writer **`WORM`** audit on immutable Azure Blob, blocking `evals/`, simple cost cap (`BUDGET_EXCEEDED`).
* **Phase 3 — V2 (Industrialization):** `LangGraph` chained workflows, multi-team FinOps, `Playwright` in sandbox, multi-AZ HA & DRP, BI analytics path, Jira/Azure Boards/SharePoint connectors, `SPIFFE`/`mTLS`, SIEM reconciliation, portal policy simulation, feedback-to-evals loop, value KPIs.
* **Phase 4 — V3 (Scale):** Additional orchestration adapters (e.g., `Microsoft Agent Framework`) and multi-domain expansion.

---

## 7. Explicit Non-Goals

* Zero automatic fallback to unauthorized or paid models on budget exhaustion.
* No `single-vm` deployments in insurance production.
* No execution of agent-generated commands or tests on the `worker`.
* No self-signing of test reports by code running inside the `sandbox`.
* No claim of pre-IDE PII redaction for direct `VS Code` Copilot usage prior to platform submission.

