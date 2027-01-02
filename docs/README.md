# Agent Harness Documentation Index

This index is the entry point for Agent Harness docs. Normative invariants live in [`../CONSTITUTION.md`](../CONSTITUTION.md); architecture/spec docs implement them.

| Directory | Document | Purpose | Status |
| :--- | :--- | :--- | :--- |
| `01-vision-and-product` | `product.md` | Problem statement, value proposition, personas, non-goals, KPIs | Ready for review |
| `01-vision-and-product` | `roadmap-v0-v1-v2.md` | Phase 0 Spike through V3 delivery plan | Aligned |
| `02-architecture` | `system-architecture.md` | 5-service split-plane, Azure targets, canonical digest, PR checks | Advanced draft (freeze after Spike) |
| `02-architecture` | `copilot-only-mode.md` | Pre-IDE boundary, branch protection, human PR policy | Aligned |
| `02-architecture` | `spike-copilot-sdk.md` | Week 1 Go/No-Go protocol and `SPK-01`–`SPK-05` matrix | Gate required |
| `02-architecture` | `repo-structure.md` | Target monorepo tree with MVP/V2/V3 delivery markers | Reference |
| `02-architecture` | `adr-log.md` | Core architecture decisions (ADR-001..ADR-009) and gates | Baseline |
| `03-security-and-governance` | `threat-model.md` | Trust boundaries, threat matrix (`TM-01`–`TM-11`), residual risks | Slice 1 baseline |
| `03-security-and-governance` | `key-management-and-github-app.md` | GitHub App key custody, short-lived tokens, required status check | Baseline |
| `04-specs-and-workflows` | `agent-dev-patch-workflow.md` | End-to-end `ticket_ref` → attestation → HITL/SoD → PR workflow | Slice 1 spec |
| `04-specs-and-workflows` | `slice-1-build-plan.md` | Build-ready user stories, use cases, engineering tasks, and WBS | Build-ready |
| `04-specs-and-workflows` | `api-contract-spec.md` | Slice 1 API contracts (`/v1/...`), auth, idempotency, error envelope | Build-ready |
| `04-specs-and-workflows` | `data-model.md` | ER model, canonical digest inputs, DB invariants, Phase 2 WORM evolution | Build-ready |
| `04-specs-and-workflows` | `acceptance-matrix.md` | Acceptance/gate matrix (ACC-01..ACC-19) mapped to evidence | Build-ready |
| `05-guides` | `local-dev-and-spike.md` | Local setup, `uv` harness execution, offline test boundaries | Slice 1 guide |
| `06-operations-and-runbooks` | `prerequisites-day1.md` | Client prerequisites before Week 1 Spike | Gate required |
| `06-operations-and-runbooks` | `kill-switch-and-incident-response.md` | Emergency disablement and containment actions | Baseline |
| `06-operations-and-runbooks` | `observability-and-service-run.md` | OTel correlation, service run matrix, health/alerts, smoke test | Build-ready |
| `06-operations-and-runbooks` | `go-live-checklist-phase2.md` | Mandatory gate before production / non-synthetic data | Gate required |
| `07-client-delivery` | `demo-playbook-dsi-rssi.md` | 12-minute stakeholder walkthrough and objection handling | Ready |
| `(root)` | `glossary.md` | Shared terminology (domain, architecture, security, regulatory) | Reference |

## Read Order (Build Phase)
1. `../CONSTITUTION.md` — non-negotiable invariants.
2. `02-architecture/system-architecture.md` + `02-architecture/adr-log.md` — system shape and locked decisions.
3. `04-specs-and-workflows/api-contract-spec.md` + `data-model.md` — build contracts.
4. `04-specs-and-workflows/slice-1-build-plan.md` + `acceptance-matrix.md` — execution and evidence gates.
5. `03-security-and-governance/*` + `06-operations-and-runbooks/*` — controls, runbooks, go-live gates.

## Hard Gate Rule
Do not freeze `system-architecture.md` or begin production Slice 1 rollout until the **Week 1 `Copilot SDK` Spike** records `GO` or `CONDITIONAL_GO_MCP_GATEWAY`.

## Doc Consistency Rules
- API paths use `/v1/...` (see `api-contract-spec.md`).
- Service naming is logical (`control-plane`, `worker`, `mcp-gateway`, `sandbox supervisor`, `publisher`); target repo layout is in `repo-structure.md`.
- Slice 1 audit is PostgreSQL (`audit_trail`, single writer `control-plane`); Phase 2 requires hash-chained WORM on Azure Immutable Blob before non-synthetic data.

