# Demo Playbook — DSI, RSSI & Compliance (`demo-playbook-dsi-rssi.md`)

## 1. Pre-Demo Setup
* Open **User Portal** (`AgentHarnessPortal.jsx`) and **Admin Portal** (`AgentHarnessAdminPortal.jsx`).
* Have terminal ready with `uv run --directory spikes/copilot_sdk_shell pytest -q`.
* Use synthetic payload (`ticket_ref=APP-42`, `jane.doe@example.invalid`, prompt-injection tool fixture).

## 2. 12-Minute Walkthrough
* **00:00–02:00:** Slice 1 boundaries (`app` team, synthetic data, `VS Code` pre-IDE blind spot).
* **02:00–04:30:** Submit run (`managed` vs `vscode_submit`) with server-derived `Entra ID` identity.
* **04:30–07:00:** Show Spike `pytest` output + external supervisor attestation bypassing `worker`.
* **07:00–09:30:** Demonstrate **`403 SOD_VIOLATION`** (`dev-1` self-approval) and **`409 STALE_DIGEST`** (digest mismatch).
* **09:30–11:00:** Approve valid canonical `bundle_sha256` (`lead-1`), show `HEAD == published_commit_sha` PR check, toggle **kill switch**.
* **11:00–12:00:** Close on Week 1 Spike gate, Phase 2 `WORM` requirement, and **Law 25 / PIPEDA / OSFI / AMF** residency sign-off.

## 3. Standard Objections
* **Human PRs blocked?** Note that the required GitHub App status check has no admin bypass; agree on the normal human PR policy with the client before production activation.
* **Where is `WORM`?** Phase 2 on Azure Immutable Blob (single writer `control-plane`); Slice 1 uses simple DB audit.
