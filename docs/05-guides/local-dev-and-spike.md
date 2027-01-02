# Local Development & Week 1 Spike Guide (`local-dev-and-spike.md`)

## 1. Prerequisites
* Python with `uv` configured for `spikes/copilot_sdk_shell/` and `packages/contracts/`.
* Synthetic fixtures only (no real policyholder data or production secrets).

## 2. Running the Offline Spike Harness
```bash
uv run --directory spikes/copilot_sdk_shell pytest -q
```

## 3. Wiring the Live Copilot SDK Adapter (Week 1)
* Implement `RealCopilotSdkAdapterStub` in `spikes/copilot_sdk_shell/src/spike_copilot_shell/adapters/sdk_stub.py`.
* Verify native shell disablement or redirection to the external sandbox supervisor (SPK-03).
* Verify 3-point egress/tool-result interception (SPK-01, SPK-02, SPK-04) and session isolation (SPK-05).
* Export `spike_report.json` and record `GO`, `CONDITIONAL_GO_MCP_GATEWAY`, or `NO_GO`.

## 4. Non-Production Boundary
* Local execution and single-vm setups are strictly for development and spike verification—not approved for insurance production.
