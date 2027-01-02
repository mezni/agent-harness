# Workflow Spec — `agent-dev-patch` (`agent-dev-patch-workflow.md`)

| Metadata | Value |
| :--- | :--- |
| **Agent** | `agent-dev-patch` (Slice 1, `app` team, synthetic data only) |
| **Trigger** | `POST /v1/runs` (`mode=managed` or `mode=vscode_submit`) |
| **Target Output** | Draft/review GitHub Pull Request on `agent/*` bound to `published_commit_sha` |

## 1. State Transitions

1. **`CREATED` → `RUNNING`:** `control-plane` validates `Entra ID` `OIDC` claims, derives `tenant_id`/`team`/`requester_id`, checks the **kill switch**, and records the run.
2. **`RUNNING` → `TESTING_IN_SANDBOX`:** `worker` (`Copilot SDK`, no local shell) produces a candidate patch and submits it to the **external sandbox supervisor**.
3. **External Attestation:** Supervisor runs a **prebuilt image** (`network disabled`), captures raw output, computes `report_sha256`, and attests directly to `control-plane` (bypassing `worker`).
4. **`TESTING_IN_SANDBOX` → `AWAITING_APPROVAL`:** `control-plane` computes canonical JSON `bundle_sha256` (`agent_version`, `base_commit_sha`, `patch_sha256`, `repo`, `report_sha256`, `run_id`, `target_branch`).
5. **`AWAITING_APPROVAL` → `APPROVED` | `REJECTED`:** Enforces **SoD** (`approver_id != requester_id` → `403 SOD_VIOLATION` on self-approval).
6. **`APPROVED` → `PUBLISHED`:** `publisher` re-checks `bundle_sha256` (`409 STALE_DIGEST` on mismatch), pushes `agent/*`, records `published_commit_sha`, opens the PR, and triggers the **GitHub App required status check** comparing `HEAD == published_commit_sha`.

## 2. Terminal Failure States
* `BLOCKED_KILL_SWITCH` (agent disabled before run creation or publish)
* `BUDGET_EXCEEDED` (hard stop; **zero automatic model fallback**)
* `FAILED` (guardrail fail-closed halt, sandbox non-zero attestation, or stale digest)

