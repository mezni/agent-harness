# Agent Harness Documentation Index

| Directory | Document | Purpose | Status |
| :--- | :--- | :--- | :--- |
| `01-vision-and-product` | `product.md` | Problem statement, value proposition, personas, non-goals, KPIs | Ready for review |
| `01-vision-and-product` | `roadmap-v0-v1-v2.md` | Phase 0 Spike through V3 delivery plan | Aligned |
| `02-architecture` | `system-architecture.md` | 5-service split-plane, Azure targets, canonical digest, PR checks | Advanced draft (freeze after Spike) |
| `02-architecture` | `copilot-only-mode.md` | Pre-IDE boundary, branch protection, human PR policy | Aligned |
| `02-architecture` | `spike-copilot-sdk.md` | Week 1 Go/No-Go protocol and `SPK-01`–`SPK-05` matrix | Gate required |
| `02-architecture` | `repo-structure.md` | Target monorepo tree with MVP/V2/V3 delivery markers | Reference |
| `03-security-and-governance` | `threat-model.md` | Trust boundaries, threat matrix (`TM-01`–`TM-11`), residual risks | Slice 1 baseline |
| `04-specs-and-workflows` | `agent-dev-patch-workflow.md` | End-to-end `ticket_ref` → attestation → HITL/SoD → PR workflow | Slice 1 spec |
| `04-specs-and-workflows` | `slice-1-build-plan.md` | Build-ready user stories, use cases, engineering tasks, and WBS | Build-ready |
| `04-specs-and-workflows` | `api-contract-spec.md` | Slice 1 API contracts, auth, idempotency, and error envelope | Build-ready |
| `04-specs-and-workflows` | `data-model.md` | ER model, canonical digest inputs, DB invariants, Phase 2 WORM evolution | Build-ready |
| `05-guides` | `local-dev-and-spike.md` | Local setup, `uv` harness execution, offline test boundaries | Slice 1 guide |
| `06-operations-and-runbooks` | `prerequisites-day1.md` | Client prerequisites before Week 1 Spike | Gate required |
| `06-operations-and-runbooks` | `observability-and-service-run.md` | OTel correlation, service run matrix, health/alerts, smoke test | Build-ready |
| `06-operations-and-runbooks` | `go-live-checklist-phase2.md` | Mandatory gate before production / non-synthetic data | Gate required |
| `07-client-delivery` | `demo-playbook-dsi-rssi.md` | 12-minute stakeholder walkthrough and objection handling | Ready |

## Hard Gate Rule
Do not freeze `system-architecture.md` or begin production Slice 1 rollout until the **Week 1 `Copilot SDK` Spike** records `GO` or `CONDITIONAL_GO_MCP_GATEWAY`.

