# Observability & Service Run Specification (`observability-and-service-run.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/observability-and-service-run.md` |
| **Scope** | Slice 1 (`app` team, synthetic data only) + Phase 2 (`WORM` + `Service Bus` alerting) |
| **Telemetry Stack** | `OpenTelemetry` (`azure-monitor-opentelemetry` distro) -> Azure Monitor / Application Insights + ACA managed OTel / Aspire Dashboard |
| **Correlation Keys** | `trace_id` (W3C `traceparent`), `run_id`, `tenant_id`, `agent_name`, `agent_version` |

---

## 1. Telemetry Architecture & Correlation Rules

Every service exports **traces**, **metrics**, and **structured JSON logs** using `azure-monitor-opentelemetry` (`configure_azure_monitor()`) alongside FastAPI instrumentation.

* **Mandatory Span / Log Attributes:**
  * `agent_harness.run_id`
  * `agent_harness.tenant_id`
  * `agent_harness.team`
  * `agent_harness.agent_name`
  * `agent_harness.agent_version`
  * `agent_harness.bundle_sha256` (attached after external sandbox attestation)
* **PII Redaction Rule:** **Never** emit raw prompts, patch bodies, tool arguments, tool outputs, GitHub App keys, or `Entra ID` tokens in spans or logs. Log SHA-256 digests (`patch_sha256`, `report_sha256`, `bundle_sha256`) and lengths only.

### Standard Metrics & Alert Thresholds

| Metric / Signal | Type | Threshold / Alert | Action |
| :--- | :--- | :--- | :--- |
| `guardrail.blocked.total{point,reason}` | Counter | > 0 `prompt_injection` spike in 5m | Page RSSI/on-call; inspect `audit_trail` by `run_id` |
| `guardrail.fail_closed.total` | Counter | >= 1 in production | Halt agent via kill switch; check guardrail dependency |
| `approval.sod_violation.total` | Counter | >= 3 attempts / 15m by same actor | Security alert (`403 SOD_VIOLATION` investigation) |
| `publish.stale_digest.total` | Counter | >= 1 (`409 STALE_DIGEST`) | Block PR merge; verify branch/bundle integrity |
| `kill_switch.blocked.total` | Counter | Any unexpected spike | Confirm authorized admin toggle |
| `budget.exceeded.total` | Counter | >= 1 (`BUDGET_EXCEEDED`, Phase 2) | Verify zero automatic fallback occurred |
| `sandbox.attestation.duration_ms` | Histogram | p95 > 120s | Check `ACA Jobs` cold start / image pull |
| `servicebus.dlq.depth` (Phase 2) | Gauge | > 0 | Investigate dead-lettered run/publish event |

---

## 2. Service Run Matrix (Local & Azure Container Apps)

| Service | Default Port | Health / Readiness | Primary Responsibility |
| :--- | :---: | :--- | :--- |
| `control-plane` | `8000` | `GET /healthz`, `GET /readyz` | `Entra ID` OIDC auth, `tenant_id` scoping, kill switch, `SoD`, `bundle_sha256`, `audit_trail` |
| `worker` | `8001` | `GET /healthz` | `Copilot SDK` orchestration (no local shell); propagates `traceparent` + `run_id` |
| `mcp-gateway` | `8002` | `GET /healthz` | Allowlisted MCP tools + 3-point fail-closed `packages/guardrails` |
| `sandbox-supervisor` | `8003` | `GET /healthz` | Launches offline `ACA Jobs` sandbox; attests directly to `control-plane` |
| `publisher` | `8004` | `GET /healthz` | `Key Vault` GitHub App tokens, `agent/*` push, PR check (`HEAD == published_commit_sha`) |

---

## 3. Running Services Locally (`uv`)

### 3.1 Minimal Environment Variables
```bash
export OTEL_SERVICE_NAME="control-plane"
export FASTAPI_OTEL_AUTO_CONFIGURE="true"
export APPLICATIONINSIGHTS_CONNECTION_STRING="<optional-in-local-dev>"
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/agent_harness"
export ENTRA_TENANT_ID="<tenant-guid>"
export ENTRA_AUDIENCE="<api-app-id-uri>"
```

### 3.2 Start Commands
```bash
# 1. Run Week 1 Spike offline gate first
uv run --directory spikes/copilot_sdk_shell pytest -q

# 2. Control Plane (FastAPI)
uv run --directory services/control-plane uvicorn control_plane.main:app --host 0.0.0.0 --port 8000 --reload

# 3. Worker (Copilot SDK adapter)
uv run --directory services/worker uvicorn worker.main:app --host 0.0.0.0 --port 8001 --reload

# 4. MCP Gateway (allowlist + 3-point guardrails)
uv run --directory services/mcp-gateway uvicorn mcp_gateway.main:app --host 0.0.0.0 --port 8002 --reload

# 5. External Sandbox Supervisor
uv run --directory services/sandbox-supervisor uvicorn sandbox-supervisor.main:app --host 0.0.0.0 --port 8003 --reload

# 6. Publisher (GitHub App + PR check)
uv run --directory services/publisher uvicorn publisher.main:app --host 0.0.0.0 --port 8004 --reload
```

## 4. Shared Python Observability Bootstrap (`packages/contracts` or `observability.py`)

```python
from __future__ import annotations

import logging
import os

from opentelemetry import trace


def configure_telemetry(service_name: str) -> None:
    """Configure Azure Monitor OpenTelemetry when a connection string is present."""
    os.environ.setdefault("OTEL_SERVICE_NAME", service_name)
    logging.basicConfig(
        level=logging.INFO,
        format='{"ts":"%(asctime)s","level":"%(levelname)s","service":"'
        + service_name
        + '","msg":"%(message)s"}',
    )

    if os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"):
        from azure.monitor.opentelemetry import configure_azure_monitor

        configure_azure_monitor()


def attach_run_context(
    *, run_id: str, tenant_id: str, team: str, agent_name: str
) -> None:
    span = trace.get_current_span()
    if span and span.is_recording():
        span.set_attribute("agent_harness.run_id", run_id)
        span.set_attribute("agent_harness.tenant_id", tenant_id)
        span.set_attribute("agent_harness.team", team)
        span.set_attribute("agent_harness.agent_name", agent_name)
```

## 5. Run Verification Checklist (Operational Smoke Test)

- Confirm `GET /healthz` returns `200 OK` on all 5 services.
- Submit a synthetic `POST /v1/runs` with `X-Trace-Id` and verify the same `trace_id` appears in `control-plane`, `worker`, `mcp-gateway`, `sandbox-supervisor`, and `publisher`.
- Trigger `POST /v1/admin/kill-switch` (`is_enabled=false`) and confirm `POST /v1/runs` and `POST /v1/runs/{run_id}/publish` are blocked in less than 1 minute with `kill_switch.blocked.total` incremented.
- Trigger a synthetic `403 SOD_VIOLATION` and `409 STALE_DIGEST` and verify both appear in `audit_trail` and emit alertable metrics.
