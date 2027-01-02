# Threat Model — Agent Harness (`threat-model.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/03-security-and-governance/threat-model.md` |
| **Status** | Slice 1 Baseline — **re-verify after Week 1 `Copilot SDK` Spike** |
| **Scope** | 5-service Split-Plane on Microsoft Azure (`control-plane`, `worker`, `sandbox` + external supervisor, `mcp-gateway`, `publisher`) |
| **Data Classification** | **Synthetic data only** in Slice 1; non-synthetic data gated on compliance sign-off (**Law 25**, **PIPEDA**, **OSFI**, **AMF**) |

---

## 1. Trust Boundaries

1. **Client / Browser → `control-plane`:** Untrusted user input; identity (`tenant_id`, `team`, `roles`) is derived exclusively from server-validated **`Microsoft Entra ID`** `OIDC` tokens.
2. **Pre-IDE (`VS Code` + Copilot) → Platform (`POST /v1/runs`):** External zone outside platform redaction. Only explicitly submitted patches (`mode=vscode_submit`) enter the governance pipeline.
3. **`control-plane` ↔ `worker` ↔ `mcp-gateway` ↔ `publisher`:** Authenticated via **`Entra ID` Managed Identities** in Slice 1 (`SPIFFE`/`mTLS` hardening in V2).
4. **External Sandbox Supervisor → `sandbox` (`ACA Jobs`):** Untrusted code executes inside a non-root container on a **prebuilt image** with **network disabled**. The **supervisor sits outside the container** and attests directly to `control-plane` without passing through `worker`.
5. **Platform → External SaaS (`GitHub`, `Copilot`):** `GitHub` writes use short-lived **GitHub App** tokens (private key in **`Azure Key Vault`**); `Copilot` prompts/context are subject to third-party residency rules.

---

## 2. Threat Matrix & Controls

| ID | Threat | Attack Vector / Failure Mode | Deterministic Control | Phase |
| :--- | :--- | :--- | :--- | :---: |
| **TM-01** | **Unapproved code reaches `main`** | Direct push, `--force`, or human/Copilot PR bypassing the platform. | Protected `main` + **required status check** emitted exclusively by our **GitHub App** (**no admin bypass**, branch up to date with `main`). *Normal human PR rule to be agreed with client.* | **Slice 1** |
| **TM-02** | **TOCTOU / Post-approval tampering** | Patch, test report, or commit `HEAD` changes after approval. | Canonical JSON **`bundle_sha256`** (`agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, `target_branch`); `publisher` returns `409 STALE_DIGEST` on mismatch and records **`published_commit_sha`**, which the PR check compares to **`HEAD`**. | **Slice 1** |
| **TM-03** | **Self-approval (SoD bypass)** | Same developer submits a run and approves it. | Server-side check `approver_id != requester_id` derived from `Entra ID` claims (`403 SOD_VIOLATION`). | **Slice 1** |
| **TM-04** | **Forged test attestation** | Untrusted code inside `sandbox` or a compromised `worker` falsifies `exit=0`. | **External sandbox supervisor** captures raw `stdout`/`stderr` outside the container, binds `report_sha256` to the tested `patch_sha256`, and sends the attestation **directly to `control-plane`**. | **Slice 1** |
| **TM-05** | **Native shell escape on `worker`** | `Copilot SDK` invokes local shell/terminal tools outside the sandbox. | Native shell **disabled or redirected to the sandbox supervisor** (**Week 1 Spike Go/No-Go gate**; fallback `CONDITIONAL_GO_MCP_GATEWAY` or `NO_GO`). | **Week 1 / Slice 1** |
| **TM-06** | **Prompt injection via tool results** | Malicious content in a file, ticket, or MCP response hijacks the model. | `packages/guardrails` invoked **fail-closed** at all 3 points (model prompt, tool args, **tool results** before re-injection). | **Slice 1** |
| **TM-07** | **Sensitive data / PII leakage** | Real PII sent to `Copilot` or leaked in logs/tool args. | **Synthetic data only** in Slice 1, egress PII redaction (`pii_guard`), explicit `VS Code` pre-IDE boundary, and compliance sign-off on **Copilot data residency** prior to Phase 2. | **Slice 1 → Phase 2** |
| **TM-08** | **Cross-tenant data exposure** | Missing `tenant_id` filter exposes another team's runs or artifacts. | Server-derived `tenant_id` scoping on every DB query + **cross-tenant test fixture** in `tests/security/`. | **Slice 1** |
| **TM-09** | **Runaway agent / compromised key** | Faulty agent keeps opening PRs or static GitHub PAT leaks. | **Simple kill switch** (checked before run creation and PR publication, effective **< 1 min**) + **short-lived GitHub App tokens** (private key in **`Azure Key Vault`**). | **Slice 1** |
| **TM-10** | **Audit log tampering** | Post-hoc modification of approvals or denials. | Single-writer simple audit in **`PostgreSQL`** for Slice 1 pilot; hash-chained **`WORM`** audit on **`Azure Blob Storage` (Immutable Blob)** before production go-live. | **Phase 2** |
| **TM-11** | **Budget exhaustion / silent fallback** | Run exceeds cap or quietly switches to an unapproved model. | Hard stop returning `BUDGET_EXCEEDED` (**zero automatic fallback** to `Ollama`/`Azure OpenAI`). | **Phase 2** |

---

## 3. Residual Risks & Explicit Acceptances (Slice 1)

* **Pre-IDE `VS Code` Copilot exchanges:** Not visible to or redacted by Agent Harness prior to `POST /v1/runs`.
* **Copilot regional residency:** Prompts/context processed by GitHub Copilot may transit outside the target Azure region depending on the contract tier; mitigated in Slice 1 by prohibiting non-synthetic data.
* **Non-WORM pilot audit:** Slice 1 stores audit events in `PostgreSQL` (single writer `control-plane`). Production go-live requires Phase 2 **`WORM`** on immutable Azure Blob.
* **Normal human PR policy:** Must be decided with the client before enabling the global required status check on `main`.

