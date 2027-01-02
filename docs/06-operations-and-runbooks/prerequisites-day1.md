# Day 1 Client Prerequisites — Agent Harness (`prerequisites-day1.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/prerequisites-day1.md` |
| **Status** | Required prior to **Week 1 Spike** kickoff |
| **Scope** | Phase 0 (`Copilot SDK` Spike) + Phase 1 (**Slice 1**: `app` team, `agent-dev-patch`, synthetic data only) |
| **Single Cloud Target** | Microsoft Azure (`Entra ID`, `ACA`, `ACA Jobs`, `PostgreSQL`, `Key Vault`, `Immutable Blob` in Phase 2) |

---

## 1. GitHub, Copilot & Branch Governance

* **GitHub Copilot licenses:** Active licenses provisioned for the pilot `app` team developers and the Spike engineer.
* **Pilot repository:** One designated org/repo for Slice 1 (`agent-dev-patch`), with a pre-agreed baseline sample of recent `app` tickets to measure lead time before kickoff.
* **GitHub App creation:** Permissions to register and install a dedicated **Agent Harness GitHub App** with least-privilege permissions (`contents: write` on `agent/*`, `pull_requests: write`, `checks: write`).
* **Branch protection on `main`:**
  * Block direct pushes and `--force` pushes.
  * Require a **status check emitted exclusively by our GitHub App** (`Agent Harness`).
  * Enforce **no administrator bypass** (*do not allow bypassing the above settings*).
  * Require **branches to be up to date with `main`** before merging.
* **Normal human PR policy (Decision Required):** Agree in writing on how normal human-authored PRs satisfy or coexist with the required status check **without introducing an unmonitored bypass**.

---

## 2. Identity & Access (`Microsoft Entra ID`)

* **App registration:** Permissions to create an `Entra ID` `OIDC` app registration for `control-plane` and the User/Admin portals.
* **Role & group mapping:** Dedicated pilot groups separating **Requesters (`app` developers)**, **Approvers (`Tech Lead` / `Architect`)**, and **Platform Admins** so `SoD` (`approver_id != requester_id`) can be validated end-to-end.
* **Inter-service identity:** Permission to assign **`Entra ID` Managed Identities** across `Azure Container Apps` (`control-plane`, `worker`, `mcp-gateway`, `publisher`).
* **Cross-tenant test fixture:** One secondary test tenant/team claim configured exclusively for automated isolation tests (`tests/security/`).

---

## 3. Microsoft Azure Infrastructure

* **Target subscription & region:** Designated Azure subscription and **confirmed region** (e.g., Canada Central / Canada East) aligned with data residency requirements.
* **Hosting & compute:** Quota to deploy **`Azure Container Apps` (`ACA`)** and **`ACA Jobs`** (sandbox execution with network disabled, non-root, prebuilt image).
* **Persistence:** **`Azure Database for PostgreSQL` (Flexible Server)** for runs, approvals, canonical `bundle_sha256`, `published_commit_sha`, and Slice 1 simple audit logs.
* **Secrets management:** **`Azure Key Vault`** provisioned to store the **GitHub App private key** and rotate short-lived credentials.
* **Container registry:** Private registry (e.g., **`ACR`**) to host the **prebuilt sandbox test image** containing all test dependencies for offline (`network disabled`) execution.

*(Note: **`Azure Blob Storage` (Immutable / `WORM`)** and **`Azure Service Bus`** are scheduled for **Phase 2**, prior to production go-live.)*

---

## 4. Security, MCP Allowlist & Compliance Sign-Off

* **Initial MCP allowlist:** Approved list of internal APIs, repositories, and domains reachable via `mcp-gateway` in Slice 1 (`Default Deny` for everything else).
* **Synthetic dataset:** Prepared **synthetic test dataset** (no real policyholder PII) for Slice 1 runs, `pii_guard` tests, and `prompt-injection` fixtures.
* **Regulatory confirmation:** Compliance sign-off confirming applicable obligations (**Law 25**, **PIPEDA**, **OSFI**, **AMF**; `SOX` only if applicable).
* **Copilot data residency acknowledgement:** Explicit confirmation that prompts and context sent to **GitHub Copilot** may transit or be inferred outside the selected Azure region depending on the contract tier, and that **no non-synthetic data** will be processed until approved in Phase 2.

---

## 5. Readiness Gate (Start of Week 1)

| Owner | Prerequisite | Status |
| :--- | :--- | :---: |
| **Client IT / GitHub Admin** | Copilot licenses, pilot repo, GitHub App permissions, `main` protection rules | `[ ] Pending` |
| **Client IAM (`Entra ID`)** | `OIDC` app registration, `app` Requester/Approver groups, Managed Identities | `[ ] Pending` |
| **Client Cloud / Azure** | Subscription + region, `ACA` / `ACA Jobs`, `PostgreSQL`, `Key Vault`, `ACR` | `[ ] Pending` |
| **Client Security / Compliance** | Initial MCP allowlist, synthetic dataset, Law 25/PIPEDA/OSFI/AMF & Copilot residency confirmation | `[ ] Pending` |
| **Client Product / `app` Lead** | Normal human PR rule agreed + baseline ticket lead-time sample | `[ ] Pending` |

