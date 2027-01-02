# Split-Plane Mode (`Copilot` in `VS Code`) (`copilot-only-mode.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/02-architecture/copilot-only-mode.md` |
| **Status** | Aligned with DSI / RSSI / Compliance review |
| **Applies To** | Slice 1 (`app` team, synthetic data only) and later phases |

---

## 1. Explicit Control Boundary

* In **`VS Code` + GitHub Copilot** mode, prompts and generated code are exchanged **outside Agent Harness** before anything is submitted to the platform.
* **Agent Harness cannot redact or inspect pre-IDE exchanges.** It governs **only what is explicitly submitted** via `POST /v1/runs` (`mode=vscode_submit`, `base_commit_sha`, `submitted_patch`, `repo`, `target_branch`).
* Because **GitHub Copilot** processing may transit or be inferred outside the chosen Azure region depending on the contract tier, **synthetic data only** is mandatory in Slice 1 until compliance confirms residency (**Law 25**, **PIPEDA**, **OSFI**, **AMF**).

---

## 2. Anti-Bypass Controls on GitHub PRs

Branch protection on `main` alone **is not enough**: it blocks direct pushes and `--force`, but it does not stop a developer from using Copilot outside the platform and opening a normal Pull Request.

To close that gap, GitHub must enforce:
1. **Required status check** emitted **exclusively by our GitHub App** (`Agent Harness`).
2. **No administrator bypass** (*do not allow bypassing the above settings*).
3. **Up-to-date branch required** before merge (*require branches to be up to date before merging*).
4. **Commit binding check:** the status check verifies that the PR **`HEAD` commit SHA** matches the **`published_commit_sha`** recorded by `publisher` and linked to a valid `bundle_sha256` approval (`SoD` satisfied).

> **Normal human PRs (Client Decision Required):** A global required status check also blocks human-authored PRs. Before activating this rule in production, the client must agree on the policy for normal human PRs without introducing an unmonitored bypass path.

---

## 3. Controls Retained vs. Out of Scope at Submission

| Control | Status | Details |
| :--- | :---: | :--- |
| **Branch isolation (`agent/*`) + GitHub PR** | Retained (100%) | Short-lived **GitHub App** token (private key in **`Azure Key Vault`**); `main` protected. |
| **Required PR status check (`HEAD == published_commit_sha`)** | Retained (100%) | Emitted only by the Agent Harness GitHub App; no admin bypass. |
| **Isolated tests (`sandbox` + external supervisor)** | Retained (100%) | Prebuilt image, network disabled; external supervisor attests `patch_sha256` + `report_sha256` directly to `control-plane`. |
| **`SoD` + canonical `bundle_sha256` (`CAS`)** | Retained (100%) | `approver_id != requester_id`; `409 STALE_DIGEST` on mismatch. |
| **Pre-IDE PII redaction / prompt filtering** | Out of scope | Exchanges in `VS Code` occur before submission; synthetic data required in Slice 1. |

