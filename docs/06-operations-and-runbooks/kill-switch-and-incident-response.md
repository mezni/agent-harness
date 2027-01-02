# Kill Switch & Incident Response (`kill-switch-and-incident-response.md`)

## 1. Emergency Disablement (< 1 Minute)
1. Set `is_enabled = false` for `(tenant_id, agent_name)` in `agent_kill_switches` (via Admin Portal or `control-plane` admin API).
2. Confirm both **run creation** (`POST /v1/runs`) and **PR publication** (`publisher`) return `BLOCKED_KILL_SWITCH` without redeploying `ACA`.

## 2. Containment Actions
* **Suspected prompt injection or tool-result bypass:** Halt active runs, inspect `audit_trail` by `run_id` / `trace_id`, and re-run `spikes/copilot_sdk_shell`.
* **Digest mismatch (`409 STALE_DIGEST`) or `SoD` alert (`403 SOD_VIOLATION`):** Block merge on the affected PR and rotate installation/session credentials if tampering is suspected.

