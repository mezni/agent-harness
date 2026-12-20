# Agent Harness — Build Roadmap

**Version:** 1.0  
**Status:** Active  
**Purpose:** Define the implementation sequence, dependencies, deliverables and acceptance criteria for Agent Harness.

## 1. Roadmap Objectives

The roadmap provides:

- An ordered implementation sequence.
- Clear milestone boundaries.
- Dependencies between components.
- Expected deliverables.
- Acceptance criteria.
- Development priorities.
- Production-readiness progression.

A milestone must not be considered complete simply because its code has been written. Its tests and acceptance criteria must also pass.

## 2. Delivery Strategy

The platform will be developed incrementally.

### Phase 1 — Foundation

Establish the repository, infrastructure, backend, frontend and persistence.

### Phase 2 — Agent Execution Foundation

Implement the agent domain, framework adapter and LLM Gateway.

### Phase 3 — Secure Capabilities

Implement tool execution, distributed workers and durable state.

### Phase 4 — Workflow and Governance

Implement orchestration, approval, integration and policy enforcement.

### Phase 5 — Enterprise Operations

Implement observability, FinOps, evaluation and production hardening.

### Phase 6 — Enterprise Deployment

Deploy to Azure and establish operational readiness.

## 3. Build Milestones

### BUILD-01 — Repository Structure

**Objective:** Establish the monorepo.

Deliverables:
- Backend directory.
- Frontend directory.
- Infrastructure directory.
- Database structure.
- Documentation structure.
- Shared scripts.
- Root configuration.

Acceptance:
- Repository structure established.
- Development conventions documented.
- Secrets excluded from version control.

Commit:

`chore: initialize Agent Harness monorepo structure`

### BUILD-02 — Local Infrastructure

**Objective:** Establish Docker Compose infrastructure.

Deliverables:
- PostgreSQL.
- Redis.
- RabbitMQ.
- RustFS.
- Environment configuration.
- Health checks.
- Persistent volumes.

Acceptance:
- Services start successfully.
- Health checks work.
- Persistent data survives normal shutdown.
- Services bind to local interfaces for development.

Commit:

`infra: add Docker Compose local infrastructure`

### BUILD-03 — Backend Foundation

Deliverables:
- FastAPI.
- uv configuration.
- Application lifecycle.
- Centralized settings.
- Logging.
- Exception handling.
- Health endpoints.

Acceptance:
- API starts.
- Health endpoints respond.
- Configuration is environment-driven.
- Infrastructure lifecycle is managed centrally.

Commit:

`feat(backend): initialize FastAPI application foundation`

### BUILD-04 — Frontend Foundation

Deliverables:
- React and TypeScript.
- Vite and pnpm.
- Routing.
- Shared layout.
- Dashboard foundation.
- UI component foundation.
- API service layer.

Acceptance:
- Frontend starts.
- Routes work.
- Shared layout is reusable.
- API base URL is configurable.

Commit:

`feat(frontend): initialize Agent Harness React application`

### BUILD-05 — PostgreSQL Foundation

Deliverables:
- Async database connection.
- Connection pooling.
- ORM base.
- Session management.
- Alembic migrations.
- Database health check.
- Initial platform metadata.

Acceptance:
- Database connection works.
- Migrations run.
- Transactions have explicit ownership.
- Integration tests pass.

Commit:

`feat(backend): add async PostgreSQL persistence foundation`

### BUILD-06 — Redis and Messaging

Deliverables:
- Redis client.
- RabbitMQ connection.
- Message publisher abstraction.
- Lifecycle management.
- Readiness checks.

Acceptance:
- Infrastructure dependencies initialize correctly.
- Messaging can publish.
- Connections close cleanly.
- Application code does not depend directly on broker-specific APIs.

### BUILD-07 — Object Storage

Deliverables:
- Object storage abstraction.
- S3-compatible adapter.
- RustFS integration.
- Upload/download/delete.
- Presigned URL support.

Acceptance:
- Upload and retrieval work.
- Tenant namespaces are enforced.
- Objects are private.
- Presigned URLs have limited lifetime.
- Credentials are not exposed.

Commit:

`feat(backend): add S3-compatible object storage infrastructure`

### BUILD-08 — Authentication and Authorization

Deliverables:
- Identity context.
- OIDC validation.
- JWT validation.
- User and tenant models.
- Permission vocabulary.
- RBAC foundation.
- Authorization dependencies.

Acceptance:
- Invalid tokens rejected.
- Tenant mismatch rejected.
- Protected APIs enforce permissions.
- Role claims are not blindly trusted.
- Identity context is trusted and immutable within execution.

Commit:

`feat(security): establish authentication and authorization foundation`

### BUILD-09 — Framework-independent Agent Core

Deliverables:
- Agent definition schema.
- Markdown/YAML parser.
- Definition validator.
- Lifecycle manager.
- Agent registry.
- Catalog service.
- Execution context.
- Execution result.
- Framework adapter contract.
- Executor contract.

Acceptance:
- Definitions parse and validate.
- Duplicate active definitions are rejected.
- Lifecycle transitions are controlled.
- Registry reload is atomic.
- Core has no framework-specific imports.

Commit:

`feat(core): establish framework-independent agent architecture`

### BUILD-10 — LangGraph Adapter

Deliverables:
- LangGraph dependency.
- Graph state.
- Graph builder.
- Model invocation node.
- Executor implementation.
- Framework adapter.
- Cancellation and timeout.
- Fake-model tests.

Acceptance:
- LangGraph implements the core executor contract.
- No LangGraph types leak into core.
- Fake model tests pass.
- Timeout and cancellation are handled.
- Input and output validation are enforced.

Commit:

`feat(runtime): add LangGraph agent execution adapter`

### BUILD-11 — LLM Gateway

Deliverables:
- Model client contract.
- Provider contract.
- Model catalog.
- Model router.
- Model access policy.
- Fake provider.
- Gateway service.
- Usage normalization.
- Cost calculation.

Acceptance:
- Provider access passes through the gateway.
- Model access policy is enforced.
- Model IDs are resolved through catalog.
- Usage is normalized.
- Cost calculation uses decimal arithmetic.
- No credentials are exposed to agents.

Commit:

`feat(llm): establish centralized LLM gateway and provider abstraction`

### BUILD-12 — Tool Registry and Tool Execution Gateway

Deliverables:
- Tool definition.
- Tool catalog.
- Tool schema validation.
- Tool registration.
- Authorization service integration.
- Tool execution gateway.
- Tool result normalization.
- Audit events.

Acceptance:
- Tools are registered and versioned.
- Agent declarations do not grant permissions.
- Unauthorized tool requests are rejected.
- Arguments are validated.
- Tenant and resource boundaries are enforced.
- Tool calls are auditable.

### BUILD-13 — Distributed Worker Execution

Deliverables:
- Worker process.
- Message consumer.
- Execution dispatcher.
- Worker registration.
- Retry handling.
- Dead-letter handling.
- Idempotency.
- Cancellation coordination.

Acceptance:
- API dispatches execution asynchronously.
- Workers process messages.
- Duplicate delivery is handled safely.
- Worker failures are recoverable.
- Long-running tasks do not block API requests.

### BUILD-14 — Durable Execution State

Deliverables:
- Execution persistence.
- State machine.
- Checkpoint storage.
- Recovery.
- Resumption.
- Concurrency control.
- Execution versioning.

Acceptance:
- Execution state survives process restart.
- Checkpoints are durable.
- Invalid state transitions are rejected.
- Concurrent updates are controlled.
- Recovery is tested.

### BUILD-15 — Workflow Engine

Deliverables:
- Workflow definition.
- Workflow registry.
- Sequential activities.
- Conditional routing.
- Parallel execution.
- Agent handoffs.
- Workflow state.
- Failure handling.

Acceptance:
- Workflows execute multiple activities.
- Conditional transitions work.
- Failed activities are handled.
- Workflow state is recoverable.
- Workflow versions are tracked.

### BUILD-16 — Human Approval and Governance

Deliverables:
- Approval request.
- Approval policy.
- Approver authorization.
- Approval lifecycle.
- Expiry.
- Audit.
- Reapproval rules.

Acceptance:
- High-risk actions require approval.
- Approval is bound to exact operation and resource.
- Approval expires.
- Modified operations invalidate approval.
- Agents cannot approve their own privileged actions.

### BUILD-17 — Enterprise Integration Layer

Deliverables:
- Connector registry.
- Credential broker.
- MCP clients.
- REST adapters.
- Integration authorization.
- Connector lifecycle.
- Integration audit.

Acceptance:
- Connectors use managed credentials.
- External operations are authorized.
- Tenant boundaries are enforced.
- Integration events are auditable.
- Agents do not directly manage credentials.

### BUILD-18 — Observability and Trace Explorer

Deliverables:
- OpenTelemetry instrumentation.
- Trace propagation.
- Execution events.
- Model-call tracing.
- Tool-call tracing.
- Policy events.
- Trace UI.
- Redaction.

Acceptance:
- Workflow and agent traces are correlated.
- Sensitive values are redacted.
- Trace access is tenant-isolated.
- Decision explanations are structured.
- Hidden chain-of-thought is not exposed.

### BUILD-19 — Usage Metering and FinOps

Deliverables:
- Durable usage collection.
- Pricing catalog.
- Pricing versioning.
- Cost calculator.
- Cost attribution.
- Budgets.
- Quotas.
- Alerts.
- Dashboards.

Acceptance:
- Usage is attributed correctly.
- Pricing versions are recorded.
- Costs are reproducible.
- Budget enforcement works.
- Estimated and reconciled costs are distinguished.

### BUILD-20 — Guardrails and Governance

Deliverables:
- Policy administration.
- Policy decision point.
- Policy enforcement point.
- Input guardrails.
- Output guardrails.
- Tool policies.
- Data classification.
- Prompt injection protection.

Acceptance:
- Default-deny behavior works.
- Policies are versioned.
- Protected actions fail closed.
- External content cannot override platform policy.
- Policy decisions are auditable.

### BUILD-21 — Evaluation and Continuous Improvement

Deliverables:
- Evaluation datasets.
- Agent evaluation.
- Workflow evaluation.
- Security evaluation.
- Regression evaluation.
- Human review.
- Improvement recommendations.

Acceptance:
- Quality and security are evaluated independently.
- Regression tests are repeatable.
- Evaluation datasets are versioned.
- Production changes require controlled approval.
- Rollback is supported.

### BUILD-22 — Frontend Platform Modules

Deliverables:
- Dashboard.
- Agent Catalog.
- Agent Designer.
- Workflow Designer.
- Execution Monitor.
- Tool Catalog.
- Integration Management.
- Trace Explorer.
- Governance Center.
- FinOps.
- Evaluation Center.
- Administration.

Acceptance:
- Features use typed APIs.
- Permissions are reflected in UI.
- Loading and error states exist.
- Tenant context is respected.
- E2E tests cover critical workflows.

### BUILD-23 — Production Hardening

Deliverables:
- Performance tests.
- Security tests.
- High availability.
- Backup and restore.
- Disaster recovery.
- Capacity planning.
- Monitoring.
- Alerting.
- Operational runbooks.

Acceptance:
- Recovery procedures are tested.
- Security findings are addressed.
- Capacity assumptions are validated.
- Critical services have defined availability targets.
- Operational ownership is documented.

### BUILD-24 — Azure Deployment

Deliverables:
- Azure architecture.
- Container hosting.
- Managed database.
- Azure Service Bus.
- Azure Blob Storage.
- Azure Key Vault.
- Entra ID.
- Networking.
- Terraform.
- CI/CD.
- Environment promotion.

Acceptance:
- Infrastructure is reproducible.
- Secrets are managed securely.
- Private connectivity is configured where required.
- Deployment and rollback are documented.
- Production monitoring is operational.

## 4. Dependency Overview

```mermaid
flowchart TD
    B01[BUILD-01 Repository]
    B02[BUILD-02 Infrastructure]
    B03[BUILD-03 Backend]
    B04[BUILD-04 Frontend]
    B05[BUILD-05 Database]
    B06[BUILD-06 Messaging]
    B07[BUILD-07 Storage]
    B08[BUILD-08 IAM]
    B09[BUILD-09 Agent Core]
    B10[BUILD-10 LangGraph]
    B11[BUILD-11 LLM Gateway]
    B12[BUILD-12 Tool Gateway]
    B13[BUILD-13 Workers]
    B14[BUILD-14 Durable State]
    B15[BUILD-15 Workflows]
    B16[BUILD-16 Approval]
    B17[BUILD-17 Integration]
    B18[BUILD-18 Observability]
    B19[BUILD-19 FinOps]
    B20[BUILD-20 Guardrails]
    B21[BUILD-21 Evaluation]
    B22[BUILD-22 Frontend Modules]
    B23[BUILD-23 Hardening]
    B24[BUILD-24 Azure]

    B01 --> B02
    B01 --> B03
    B01 --> B04
    B02 --> B05
    B02 --> B06
    B02 --> B07
    B03 --> B08
    B05 --> B08
    B08 --> B09
    B09 --> B10
    B10 --> B11
    B11 --> B12
    B06 --> B13
    B12 --> B13
    B13 --> B14
    B14 --> B15
    B15 --> B16
    B12 --> B17
    B13 --> B18
    B11 --> B19
    B12 --> B20
    B18 --> B21
    B15 --> B22
    B16 --> B23
    B17 --> B23
    B18 --> B23
    B19 --> B23
    B20 --> B23
    B21 --> B23
    B23 --> B24
```

Dependencies are logical prerequisites, not a requirement to complete every milestone serially. Independent workstreams may proceed in parallel when their contracts are stable.

## 5. Cross-cutting Requirements

Every milestone must consider:

- Security.
- Tenant isolation.
- Observability.
- Error handling.
- Configuration.
- Testing.
- Documentation.
- API compatibility.
- Operational readiness.

## 6. Milestone Governance

Each BUILD milestone must contain:

1. Objective.
2. Scope.
3. Architecture references.
4. Prerequisites.
5. Files and modules.
6. Implementation.
7. Tests.
8. Security considerations.
9. Acceptance criteria.
10. Git commit message.

A milestone is not complete until its acceptance criteria are verified.

## 7. Progress Tracking

Maintain the following status values:

- NOT_STARTED.
- IN_PROGRESS.
- IMPLEMENTED.
- TESTING.
- BLOCKED.
- COMPLETED.

Do not use COMPLETED unless the acceptance criteria and required tests have been verified.

The roadmap is a living document. Update it when milestone scope, dependencies or implementation decisions change.
