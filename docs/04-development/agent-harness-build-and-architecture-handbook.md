# Agent Harness — Build and Architecture Handbook

**Document type:** Platform Architecture & Implementation Handbook  
**Project:** Agent Harness  
**Version:** 1.0  
**Status:** Living Technical Baseline  
**Purpose:** Enable independent teams to understand, rebuild, extend and operate Agent Harness using different programming languages and technology stacks.

---

# 1. Purpose and Scope

## 1.1 Purpose

This document defines how to build Agent Harness from an architectural and engineering perspective.

It captures:

- Product vision and platform responsibilities.
- Architecture principles and architectural decisions.
- Core concepts and domain terminology.
- System boundaries and component responsibilities.
- Technology-independent contracts.
- Security and governance constraints.
- Infrastructure and deployment requirements.
- Development sequence and build milestones.
- Testing and production-readiness expectations.
- Language and framework portability requirements.

The document must be sufficient for a different engineering team to rebuild the platform without depending on the original implementation language or framework.

## 1.2 What is Agent Harness?

Agent Harness is an enterprise-grade Agent Execution Platform.

It provides a reusable foundation to define, register, execute, orchestrate, govern, monitor and continuously improve AI agents across multiple business domains.

Examples of supported domains:

- Software Engineering.
- Solution and Enterprise Architecture.
- Business Intelligence.
- Data Engineering.
- DevOps and Cloud Operations.
- Business Process Automation.
- Enterprise Knowledge Management.

Agent Harness is not a chatbot application.

It is an execution and governance platform that provides common capabilities to specialized agents.

## 1.3 Primary objectives

1. Standardize agent definition and lifecycle management.
2. Provide a controlled execution environment.
3. Support multiple agent frameworks.
4. Support multiple LLM providers.
5. Integrate securely with enterprise information systems.
6. Orchestrate multi-agent workflows.
7. Enforce security and governance independently of agent reasoning.
8. Provide execution observability and auditability.
9. Measure quality, reliability and operational costs.
10. Support horizontal scalability and enterprise deployment.

---

# 2. Foundational Architecture Principles

The following principles are mandatory.

## 2.1 Framework independence

The platform must not depend on a single agent framework.

LangGraph is the initial execution framework, but the architecture must allow future integration with Microsoft Agent Framework or other frameworks.

Framework-specific APIs must remain inside adapters.

The platform's domain contracts must not import framework-specific classes.

## 2.2 Separation of concerns

Separate:

- Domain logic.
- Application orchestration.
- Infrastructure implementations.
- External integrations.
- Agent execution frameworks.
- Model provider implementations.

A provider or framework change must not require rewriting business-domain logic.

## 2.3 Configuration-driven agent definitions

Agent definitions describe agent identity, instructions, capabilities, model preferences, limits and data contracts.

Agent definitions are declarative.

They are not executable application code and cannot grant themselves security permissions.

## 2.4 Execution code is platform-controlled

The harness controls:

- Agent loading.
- Context creation.
- Model access.
- Tool access.
- Execution limits.
- Workflow state.
- Policy enforcement.
- Result validation.
- Audit and telemetry.

## 2.5 Security by design

Security must be enforced by platform services, not by instructions written in agent prompts.

An agent must never be able to bypass the platform's authorization boundaries.

## 2.6 Asynchronous and distributed execution

Long-running executions must not block API request handlers.

Execution workloads must eventually run in independently scalable workers.

## 2.7 Human control

High-risk operations require appropriate human approval.

Agents may recommend or prepare actions but cannot autonomously change platform security boundaries.

---

# 3. Conceptual Domain Model

## 3.1 Agent

An Agent is a specialized execution unit with:

- Unique identity.
- Version.
- Role and instructions.
- Model configuration.
- Declared capabilities.
- Declared tool requirements.
- Input and output contracts.
- Execution limits.
- Lifecycle status.

An agent is not necessarily a single LLM call. It may execute a graph or a more complex workflow.

## 3.2 Agent Definition

An Agent Definition is the declarative specification used to register and configure an agent.

Initial implementation format:

Markdown with YAML frontmatter.

Conceptual example:

```yaml
id: architecture-advisor
name: Architecture Advisor
version: 1.0.0
category: architecture
status: active

model:
  provider: configurable
  model_id: configurable
  temperature: 0.2

capabilities:
  - architecture_analysis

tools: []

limits:
  max_iterations: 10
  max_execution_seconds: 300
  max_tokens: 8000
```

The Markdown body contains the agent's instructions.

The format is an implementation choice, not an architectural requirement. Another implementation may use JSON, YAML, database records or a versioned API.

The semantic contract must remain equivalent.

## 3.3 Agent Registry

The Agent Registry manages registered agent definitions.

Responsibilities:

- Load definitions.
- Parse definitions.
- Validate definitions.
- Detect duplicate identifiers and versions.
- Retrieve active definitions.
- Expose catalog information.
- Support controlled lifecycle changes.

The initial implementation uses an in-memory registry loaded at application startup.

A future production implementation may use a database-backed catalog and versioned definition storage.

## 3.4 Agent Runtime

The Agent Runtime executes an agent.

Responsibilities:

1. Retrieve the definition.
2. Receive trusted execution context.
3. Validate input.
4. Resolve the model.
5. Build the execution environment.
6. Execute through a framework adapter.
7. Enforce limits.
8. Validate output.
9. Return a normalized result.
10. Emit execution events.

## 3.5 Agent Framework Adapter

An adapter translates platform execution contracts into framework-specific operations.

Examples:

- LangGraph Adapter.
- Microsoft Agent Framework Adapter.
- Future framework adapters.

The core must not depend on any of these implementations.

## 3.6 Workflow Engine

The Workflow Engine coordinates agents and activities.

It supports:

- Sequential execution.
- Parallel execution.
- Conditional routing.
- Agent handoffs.
- Human approval.
- Retry and recovery.
- Durable state.
- Workflow cancellation.

An agent executes a task; a workflow coordinates a business process.

## 3.7 LLM Gateway

The LLM Gateway centralizes access to model providers.

It is responsible for:

- Provider abstraction.
- Model catalog.
- Model routing.
- Credentials.
- Model-access policy.
- Usage metering.
- Cost calculation.
- Rate limiting.
- Resilience.
- Observability.

Agents must never directly manage provider credentials.

## 3.8 Tool Execution Gateway

The Tool Execution Gateway is the controlled boundary between agents and external capabilities.

It provides:

- Tool discovery.
- Tool registration.
- Tool authorization.
- Argument validation.
- Execution.
- Result normalization.
- Audit events.
- Rate limiting.
- Approval enforcement.

An agent declaring a tool does not automatically gain permission to use it.

## 3.9 Enterprise Integration Layer

The Integration Layer manages connectivity to enterprise systems.

Examples:

- GitHub and GitLab.
- Databases.
- Microsoft 365.
- Jira.
- SharePoint.
- Cloud services.
- Enterprise REST APIs.
- MCP servers.

It owns connector configuration, credentials, identity propagation and external-system authorization.

The agent runtime must not directly manage enterprise credentials.

---

# 4. High-Level Architecture

## 4.1 Logical layers

The platform is organized into six major layers.

### Layer 1 — Presentation

Responsibilities:

- Administration UI.
- Agent catalog.
- Workflow management.
- Execution monitoring.
- Trace exploration.
- Cost dashboards.
- Governance interfaces.

Technology-independent requirement: the UI communicates through platform APIs, not directly with execution frameworks or model providers.

### Layer 2 — Control Plane

Responsibilities:

- API gateway.
- Authentication.
- Authorization.
- Tenant and project management.
- Agent catalog APIs.
- Workflow APIs.
- Policy management.
- Administrative operations.

### Layer 3 — Agent Harness Core

Responsibilities:

- Agent definition contracts.
- Agent registry.
- Runtime contracts.
- Execution context.
- Framework adapter interfaces.
- Workflow contracts.
- Tool registry contracts.
- Policy enforcement interfaces.
- Lifecycle management.

This layer contains the platform's most important technology-independent business contracts.

### Layer 4 — Execution Infrastructure

Responsibilities:

- Worker processes.
- Message broker.
- Agent framework implementations.
- LLM Gateway.
- Database.
- Cache.
- Object storage.
- Checkpoint storage.
- Observability infrastructure.

### Layer 5 — Enterprise Integration Layer

Responsibilities:

- Connector registry.
- MCP clients and servers.
- REST adapters.
- Credential broker.
- External authorization.
- Integration policies.
- Traffic control.
- Audit.

### Layer 6 — Enterprise Systems

Examples:

- Source control platforms.
- Databases.
- Data platforms.
- Cloud infrastructure.
- Enterprise applications.
- Collaboration platforms.

## 4.2 Logical architecture diagram

```mermaid
flowchart TB
    UI[Presentation Layer]

    subgraph CP[Control Plane]
        API[Platform API]
        IAM[Identity and Authorization]
        CAT[Agent Catalog]
        POL[Policy Management]
    end

    subgraph CORE[Agent Harness Core]
        REG[Agent Registry]
        RT[Agent Runtime]
        WF[Workflow Engine]
        TR[Tool Registry]
        AD[Framework Adapters]
    end

    subgraph INFRA[Execution Infrastructure]
        WORK[Execution Workers]
        LG[LLM Gateway]
        DB[(PostgreSQL)]
        CACHE[(Redis)]
        MQ[Message Broker]
        OBJ[(Object Storage)]
        OBS[Observability]
    end

    subgraph INT[Enterprise Integration Layer]
        IG[Integration Gateway]
        CB[Credential Broker]
        MCP[MCP Clients and Servers]
    end

    EXT[Enterprise Systems]

    UI --> API
    API --> IAM
    API --> CAT
    API --> POL
    API --> CORE

    REG --> RT
    RT --> AD
    AD --> WORK
    RT --> LG
    RT --> TR
    WF --> RT

    WORK --> MQ
    WORK --> DB
    WORK --> CACHE
    WORK --> OBJ
    WORK --> OBS

    TR --> IG
    IG --> CB
    IG --> MCP
    MCP --> EXT
```

---

# 5. Critical Architectural Decisions

## ADR-001 — Framework-independent core

**Decision:** Agent Harness core contracts must not depend on a specific agent framework.

**Reason:** Support framework evolution and multiple implementations without rewriting the platform.

**Consequence:** Framework-specific adapters are required.

## ADR-002 — Initial framework: LangGraph

**Decision:** Use LangGraph for the initial execution implementation.

**Reason:** It provides graph-based execution and state-management capabilities.

**Constraint:** LangGraph remains an infrastructure implementation.

## ADR-003 — Future framework support

**Decision:** Preserve an adapter boundary for Microsoft Agent Framework and other frameworks.

**Constraint:** Do not mix different framework checkpoint formats or silently change frameworks during an active execution.

## ADR-004 — Agent definition format

**Decision:** Start with Markdown and YAML frontmatter.

**Reason:** Human-readable, versionable and convenient for source control.

**Constraint:** Definitions remain declarative and cannot contain executable code or credentials.

## ADR-005 — Language selection

**Decision:** Python is the initial backend implementation language.

**Reason:** Mature AI, model-provider, MCP and agent-framework ecosystem.

**Constraint:** Domain contracts and architecture must remain language-independent.

## ADR-006 — API and frontend separation

**Decision:** Use a separate frontend and backend.

Initial technologies:

- React.
- TypeScript.
- FastAPI.

**Constraint:** The frontend must not access infrastructure components directly.

## ADR-007 — Asynchronous execution

**Decision:** Use asynchronous APIs and independently scalable execution workers.

**Reason:** Model calls and enterprise integrations are predominantly I/O-bound.

**Constraint:** Long-running workflows must not execute inside synchronous API request lifecycles.

## ADR-008 — Initial database

**Decision:** PostgreSQL is the platform metadata and persistence database.

**Responsibilities:**

- Tenants.
- Users.
- Memberships.
- Agent catalog metadata.
- Executions.
- Workflow state.
- Policies.
- Usage records.
- Audit metadata.

## ADR-009 — Redis

**Decision:** Redis is used for caching and transient coordination.

**Constraint:** Redis must not become the sole durable store for business execution state.

## ADR-010 — Messaging

**Decision:** RabbitMQ is the initial local message broker.

Azure Service Bus is a possible future enterprise deployment option.

**Constraint:** Messaging contracts must remain provider-independent.

## ADR-011 — Object storage

**Decision:** Use S3-compatible object storage locally, initially RustFS.

Azure Blob Storage is a possible future production implementation.

**Responsibilities:**

- Execution artifacts.
- Large outputs.
- Reports.
- Attachments.
- Workflow artifacts.

**Constraint:** Application code must use an object-storage abstraction.

## ADR-012 — Authentication

**Decision:** Use OIDC-compatible authentication.

Microsoft Entra ID is an intended enterprise integration option.

**Constraint:** Token validation, identity resolution and platform authorization remain separate concerns.

## ADR-013 — Authorization

**Decision:** Start with RBAC and evolve to RBAC plus ABAC.

**Constraint:** Default deny, least privilege and tenant isolation are mandatory.

## ADR-014 — Model access

**Decision:** All model access passes through the LLM Gateway.

**Constraint:** Agents and framework adapters do not manage provider credentials.

## ADR-015 — Tool access

**Decision:** All external tool execution passes through a controlled Tool Execution Gateway.

**Constraint:** Agent definitions cannot grant permissions.

## ADR-016 — Observability

**Decision:** Use OpenTelemetry as the platform observability standard.

**Constraint:** Do not expose or store hidden chain-of-thought. Use structured execution events and decision explanations.

## ADR-017 — Local-first development

**Decision:** Build and validate the platform locally using Docker Compose before implementing Azure deployment.

**Reason:** Establish a reproducible development foundation before introducing cloud-specific dependencies.

---

# 6. Technology Baseline

The initial implementation uses the following stack.

| Concern | Initial technology | Architectural requirement |
|---|---|---|
| Backend | Python | Service implementation |
| API | FastAPI | HTTP API |
| Dependency management | uv | Reproducible dependencies |
| Frontend | React + TypeScript | Presentation |
| Frontend tooling | Vite + pnpm | Build and package management |
| UI | Tailwind + shadcn/ui | Component system |
| Agent framework | LangGraph | Framework adapter |
| Future framework | Microsoft Agent Framework | Alternative adapter |
| Agent definitions | Markdown + YAML | Declarative configuration |
| Model access | LLM Gateway | Provider-independent access |
| Database | PostgreSQL | Durable metadata |
| Cache | Redis | Transient state |
| Messaging | RabbitMQ | Asynchronous dispatch |
| Object storage | RustFS | S3-compatible artifact storage |
| Identity | OIDC | Authentication |
| Authorization | RBAC + ABAC | Policy enforcement |
| Secrets | Secrets manager | Credential protection |
| Observability | OpenTelemetry | Tracing and metrics |
| Testing | pytest, Vitest, Playwright | Automated quality |
| Local deployment | Docker Compose | Reproducible environment |
| Future deployment | Azure | Enterprise hosting |
| Infrastructure as Code | Terraform | Infrastructure provisioning |

This table describes the initial technology choices, not mandatory technologies for alternative implementations.

---

# 7. Build Progress and Implementation Sequence

The build sequence is organized into milestones.

A milestone is considered complete only after its implementation, tests and acceptance criteria have been verified.

The following records the design and implementation guidance established so far. It does not imply that all work has been executed in the repository.

## BUILD-01 — Repository Structure and Development Foundation

**Objective:** Establish the monorepo and development conventions.

Expected structure:

```text
agent-harness/
├── backend/
├── frontend/
├── infrastructure/
│   ├── docker/
│   ├── terraform/
│   └── scripts/
├── database/
│   ├── migrations/
│   └── seeds/
├── docs/
│   ├── 01-product/
│   ├── 02-architecture/
│   ├── 03-security/
│   ├── 04-development/
│   ├── 05-operations/
│   ├── 06-enterprise-integration/
│   └── presentations/
├── scripts/
├── tests/
│   ├── integration/
│   ├── e2e/
│   └── performance/
├── .github/
├── .env.example
├── .gitignore
├── .editorconfig
├── .dockerignore
├── Makefile
├── README.md
└── docker-compose.yml
```

**Key constraints:**

- Clear separation between frontend and backend.
- Infrastructure configuration is version controlled.
- Secrets are excluded from Git.
- Documentation is part of the repository.
- Root-level development commands should be reproducible.

**Expected commit:**

`chore: initialize Agent Harness monorepo structure`

## BUILD-02 — Local Infrastructure

**Objective:** Establish local infrastructure using Docker Compose.

Services:

- PostgreSQL.
- Redis.
- RabbitMQ.
- RustFS.

Expected capabilities:

- Persistent volumes.
- Health checks.
- Environment-based configuration.
- Local-only port binding.
- Reproducible startup.

**Important implementation decisions:**

- PostgreSQL host port may use 5433 when 5432 is already occupied.
- Inside the Docker network, PostgreSQL remains accessible through its container port.
- RustFS replaces the initial MinIO proposal.
- Credentials are loaded from environment configuration.
- Named volumes are retained during normal shutdown.

Example commands:

```bash
docker compose --env-file .env config --quiet
docker compose --env-file .env up -d
docker compose --env-file .env ps
```

**Expected commit:**

`infra: add Docker Compose local infrastructure`

## BUILD-03 — Backend Foundation

**Objective:** Initialize the backend application.

Initial implementation:

- FastAPI application.
- uv package management.
- Pydantic settings.
- Logging foundation.
- Exception handling.
- Health endpoints.
- Application package structure.

Expected health endpoints:

```text
GET /health/live
GET /health/ready
```

**Constraints:**

- Configuration must not be scattered throughout the application.
- Secrets must not be committed.
- Readiness checks must reflect actual dependency availability.
- Application lifecycle must own infrastructure startup and shutdown.

**Expected commit:**

`feat(backend): initialize FastAPI application foundation`

## BUILD-04 — Frontend Foundation

**Objective:** Establish the frontend application.

Initial implementation:

- React.
- TypeScript.
- Vite.
- pnpm.
- React Router.
- TanStack Query.
- Zustand.
- Tailwind.
- shadcn/ui.
- Common layout and dashboard foundation.

**Constraints:**

- API communication through a service layer.
- Reusable UI components.
- Separation between feature modules and shared components.
- Typed API contracts.
- Centralized error handling.

**Expected commit:**

`feat(frontend): initialize Agent Harness React application`

## BUILD-05 — PostgreSQL Foundation

**Objective:** Establish durable relational persistence.

Expected capabilities:

- Database connection management.
- Connection pooling.
- Transaction management.
- ORM or repository abstraction.
- Migration management.
- Database health checks.
- Initial platform metadata models.

**Initial implementation direction:**

- SQLAlchemy 2.x asynchronous engine.
- asyncpg.
- Alembic migrations.

**Important constraints:**

- Database sessions must have explicit lifecycle management.
- Application services own transaction boundaries.
- No implicit commit in generic session dependencies.
- Tenant-owned data must be tenant-scoped.
- Use timezone-aware timestamps.
- Use database constraints for important integrity rules.

**Expected commit:**

`feat(backend): add async PostgreSQL persistence foundation`

## BUILD-06 — Redis and Messaging Abstraction

**Objective:** Establish caching and asynchronous messaging infrastructure.

Responsibilities:

- Redis connection lifecycle.
- RabbitMQ connection lifecycle.
- Message publishing abstraction.
- Readiness checks.
- Infrastructure dependency injection.

**Architectural constraints:**

- Application services must not depend directly on RabbitMQ-specific APIs.
- Message publishing must be abstracted.
- Message processing must assume at-least-once delivery.
- Consumers must be idempotent.
- Redis must not be the only durable execution store.

## BUILD-07 — Object Storage Abstraction

**Objective:** Establish artifact storage.

Initial implementation:

- S3-compatible client.
- RustFS local backend.
- Object storage abstraction.
- Upload, download and delete.
- Presigned URLs.
- Startup initialization.

**Object key convention:**

```text
tenants/{tenant_id}/projects/{project_id}/executions/{execution_id}/artifacts/{artifact_id}
```

**Security constraints:**

- No public buckets.
- No provider credentials exposed to clients.
- Short-lived presigned URLs.
- Tenant-specific object namespaces.
- Server-generated object keys.
- Upload size and content-type validation.
- No secrets in object metadata.
- Presigned URLs must not be logged.

**Implementation consideration:** Synchronous storage SDK operations must not block an asynchronous application event loop. Use an appropriate asynchronous client or controlled thread offloading.

**Expected commit:**

`feat(backend): add S3-compatible object storage infrastructure`

## BUILD-08 — Authentication and Authorization Foundation

**Objective:** Establish trusted identity and authorization boundaries.

### Identity types

The platform distinguishes:

- HUMAN.
- SERVICE.
- AGENT.
- EXECUTION.

An agent identity is not a human identity.

An execution identity represents a specific execution context.

### Initial identity context

The conceptual identity context includes:

- Subject identifier.
- Tenant identifier.
- Identity type.
- Roles.
- Scopes.
- Issuer.
- Authentication method.

### Authentication

Initial approach:

- OIDC.
- JWT validation.
- Signature verification.
- Issuer validation.
- Audience validation.
- Expiration validation.
- JWKS key resolution.

### Authorization

Initial approach:

- RBAC.
- Permission vocabulary.
- Role-to-permission mapping.
- Tenant mismatch protection.
- FastAPI authorization dependencies.

### Important constraints

- Do not trust arbitrary role claims without a trusted authorization mapping.
- Do not accept tenant identity from an untrusted request body as authoritative.
- Tenant membership must be explicitly represented.
- A user may belong to multiple tenants.
- Agent identities must not inherit human permissions automatically.
- Platform administration must be restricted.
- Authorization must be enforced server-side.

**Known evolution requirement:** a dedicated tenant membership model is needed for complete multi-tenant user membership management.

**Expected commit:**

`feat(security): establish authentication and authorization foundation`

## BUILD-09 — Framework-independent Agent Core

**Objective:** Establish the core agent domain contracts and definition management.

### Agent definition schema

The initial schema includes:

- ID.
- Name.
- Version.
- Description.
- Category.
- Status.
- Model configuration.
- Capabilities.
- Tool declarations.
- Execution limits.
- Input schema.
- Output schema.

### Definition parser

Responsibilities:

- Read Markdown definitions.
- Parse YAML frontmatter.
- Validate YAML structure.
- Validate the definition schema.
- Reject malformed definitions.

Use safe YAML parsing.

### Agent lifecycle

Initial lifecycle states:

- DRAFT.
- VALIDATED.
- ACTIVE.
- DEPRECATED.
- DISABLED.

Lifecycle state is platform-managed.

The definition's declared status is not sufficient authorization to activate an agent.

### Agent Registry

Initial capabilities:

- Load definitions.
- Detect duplicate identifiers.
- Retrieve definitions.
- Retrieve instructions.
- List definitions.
- Replace registry state only after successful validation.

Initial registry is in memory.

### Execution context

Conceptual fields:

- Execution ID.
- Agent ID.
- Agent version.
- Trusted identity context.
- Input data.
- Correlation ID.
- Creation timestamp.

### Execution result

Normalized result contract:

- Execution ID.
- Status.
- Output.
- Error code.
- Sanitized error message.
- Start timestamp.
- Completion timestamp.

### Framework contract

The core defines an `AgentExecutor` interface with:

- `execute(definition, instructions, context)`.
- `cancel(execution_id)`.

The core also defines an `AgentFrameworkAdapter` interface with:

- Adapter name.
- Adapter version.
- Executor factory.

**Critical constraints:**

- No framework-specific imports in core.
- Agent definitions do not grant tool permissions.
- Input and output contracts must be validated.
- Errors must be sanitized.
- Execution context must come from trusted application services.

**Expected commit:**

`feat(core): establish framework-independent agent architecture`

## BUILD-10 — LangGraph Execution Adapter

**Objective:** Implement the first framework adapter.

Initial graph:

```text
START
  |
  v
Invoke Model
  |
  v
END
```

Responsibilities:

- Build a LangGraph graph.
- Invoke the model client contract.
- Map graph state to normalized execution results.
- Handle timeout.
- Handle cancellation.
- Handle framework errors.

### Key decision

LangGraph is an adapter implementation, not a core dependency.

### Initial scope limitations

- Single model invocation.
- No unrestricted tool execution.
- No durable checkpoints.
- No framework-dependent business contracts.
- No provider-specific credential management.

### Required safeguards

- Execution timeout.
- Input validation.
- Output validation.
- Sanitized errors.
- Cancellation propagation.
- Trusted execution metadata.

**Important distinction:** LangGraph recursion limits are not equivalent to an explicit model/tool iteration budget. Multi-step execution must enforce its own budget.

**Expected commit:**

`feat(runtime): add LangGraph agent execution adapter`

## BUILD-11 — LLM Gateway Foundation

**Objective:** Establish centralized model access.

### Responsibilities

- Provider abstraction.
- Model catalog.
- Model routing.
- Tenant model-access policy.
- Usage normalization.
- Cost calculation.
- Provider error normalization.

### Initial contracts

Model request:

- System prompt.
- User prompt.
- Platform model ID.
- Temperature.
- Maximum tokens.
- Trusted tenant ID.
- Execution ID.
- Agent ID.
- Response format.

Model response:

- Content.
- Usage.
- Provider.
- Model ID.
- Finish reason.

### Initial components

- `ModelClient`.
- `LLMProvider`.
- `ModelCatalog`.
- `ModelRouter`.
- `ModelAccessPolicy`.
- `UsageRecorder`.
- Cost calculator.
- Fake provider.
- `LLMGatewayService`.

### Cost calculation

Use decimal arithmetic.

Distinguish:

- Input tokens.
- Output tokens.
- Cached input tokens.
- Estimated cost.
- Reconciled cost.

Pricing must be versioned and dated.

### Important implementation constraints

- Provider credentials never enter agent definitions.
- Provider access must pass through the gateway.
- Tenant model access defaults to denied.
- Provider-specific errors must be normalized.
- Automatic fallback must respect data residency and privacy.
- Model usage must be attributable to tenant, project, agent and execution.
- The fake provider is for testing, not production.

### Remaining work within this milestone

The initial design establishes the gateway foundation. Production readiness still requires:

- Durable usage persistence.
- Versioned pricing persistence.
- Credential broker integration.
- Provider-specific adapters.
- Timeouts and resilience.
- Distributed rate limiting.
- Provider health management.
- Audit and tracing integration.

**Expected commit:**

`feat(llm): establish centralized LLM gateway and provider abstraction`

---

# 8. Technology-independent Contracts

A rebuild in another language must preserve the following contracts even if the implementation syntax changes.

## 8.1 Agent definition contract

A definition must include:

```text
AgentDefinition
  id
  name
  version
  description
  category
  status
  instructions
  model_configuration
  declared_capabilities
  declared_tool_requirements
  execution_limits
  input_schema
  output_schema
```

## 8.2 Execution contract

```text
AgentExecutor

execute(
    agent_definition,
    instructions,
    trusted_execution_context
) -> AgentExecutionResult

cancel(
    execution_id
) -> CancellationResult
```

## 8.3 Model contract

```text
ModelClient

complete(
    model_request
) -> model_response
```

The contract must not expose provider SDK types.

## 8.4 Tool execution contract

Future contract:

```text
ToolExecutionGateway

execute(
    trusted_execution_context,
    tool_identifier,
    validated_arguments
) -> ToolExecutionResult
```

Authorization must happen before external execution.

## 8.5 Workflow contract

Future contract:

```text
WorkflowEngine

start(
    workflow_definition,
    trusted_execution_context,
    input
) -> WorkflowExecution

get_status(
    workflow_execution_id
) -> WorkflowStatus

cancel(
    workflow_execution_id
) -> CancellationResult
```

## 8.6 Message contract

Messages must include:

- Message ID.
- Event type.
- Tenant ID.
- Correlation ID.
- Execution ID where applicable.
- Creation timestamp.
- Schema version.
- Payload.

Consumers must support idempotent processing.

---

# 9. Security Architecture and Non-Negotiable Constraints

Security is an architectural concern across all layers.

## 9.1 Zero Trust

Do not assume that a component is trusted merely because it operates inside the platform network.

Authenticate and authorize every sensitive boundary.

## 9.2 Least privilege

Grant the minimum permissions necessary for each:

- User.
- Service.
- Agent.
- Execution.
- Integration.
- Tool.

## 9.3 Default deny

If an authorization decision cannot be established, reject the protected action.

A policy service outage must not silently allow privileged operations.

## 9.4 Tenant isolation

Tenant isolation must apply to:

- Database access.
- Agent definitions.
- Execution state.
- Artifacts.
- Logs and traces.
- Usage records.
- Credentials.
- Integration connections.

Tenant identifiers must come from trusted authentication and execution context.

## 9.5 Prompt injection protection

Treat all external content as untrusted data.

Examples:

- Source code.
- README files.
- Documents.
- Web pages.
- Database records.
- MCP responses.
- Tool outputs.

External content must never override system instructions, platform policies or security rules.

## 9.6 Tool security

Tool execution must enforce:

- Tool allowlists.
- Argument validation.
- Resource-level authorization.
- Tenant boundaries.
- Rate limits.
- Audit.
- Approval for high-risk operations.

## 9.7 Human approval

Approvals must be bound to:

- Approver identity.
- Tenant.
- Project.
- Resource.
- Exact proposed action.
- Relevant version or commit SHA.
- Workflow ID.
- Timestamp.
- Expiry.

A change to the underlying action must invalidate the previous approval.

## 9.8 Secrets

Credentials must be managed through a secrets manager or credential broker.

Never store credentials in:

- Agent definitions.
- Prompts.
- Frontend configuration.
- Logs.
- Traces.
- Model outputs.

## 9.9 LLM safety

The platform must not expose hidden chain-of-thought.

Use structured explanations such as:

- Decision reason.
- Selected capability.
- Policy result.
- Evidence references.
- Tool execution history.
- Validation result.

## 9.10 Auditability

Sensitive operations must produce auditable events.

Audit records should be tamper-evident and have defined retention policies.

---

# 10. Distributed Execution Architecture

The platform is designed to evolve toward distributed execution.

## 10.1 Control Plane

Responsible for:

- APIs.
- Authentication.
- Authorization.
- Catalog.
- Policies.
- Execution admission.
- Administrative operations.

## 10.2 Data Plane

Responsible for:

- Agent execution.
- Workflow execution.
- Tool execution.
- Integration calls.
- Model calls.

## 10.3 Execution lifecycle

Conceptual flow:

```text
Client
  |
  v
API Gateway
  |
  v
Authentication and Authorization
  |
  v
Execution Admission
  |
  v
Persist Execution
  |
  v
Publish Execution Message
  |
  v
Worker
  |
  v
Agent Runtime
  |
  v
Framework Adapter
  |
  v
LLM Gateway / Tool Gateway
  |
  v
Persist Result and Events
  |
  v
Notify Client
```

## 10.4 Execution APIs

Initial API design:

```text
POST /executions

GET /executions/{execution_id}

POST /executions/{execution_id}/cancel

GET /executions/{execution_id}/events
```

Server-Sent Events may initially be used for execution event streaming.

## 10.5 Delivery semantics

Assume at-least-once message delivery.

Therefore:

- Consumers must be idempotent.
- Execution state transitions must be controlled.
- Tool operations must use idempotency keys where supported.
- Duplicate message processing must not cause uncontrolled duplicate external actions.
- Failed messages must have a recovery or dead-letter strategy.

## 10.6 Persistence responsibilities

PostgreSQL:

- Execution metadata.
- Workflow metadata.
- State transitions.
- Policies.
- Usage records.
- Audit metadata.

Redis:

- Cache.
- Transient coordination.
- Short-lived locks where justified.

Object storage:

- Large artifacts.
- Reports.
- Attachments.
- Execution outputs.

Message broker:

- Work dispatch.
- Execution events.
- Integration events.

---

# 11. Observability and Explainability

The platform must provide visibility into what happened during execution.

## 11.1 Trace hierarchy

```text
Workflow
  |
  +-- Agent Execution
        |
        +-- LLM Call
        |
        +-- Tool Call
        |
        +-- Policy Decision
        |
        +-- Approval
```

## 11.2 Required metadata

- Tenant ID.
- User ID or initiating service identity.
- Execution ID.
- Workflow ID.
- Agent ID and version.
- Framework and version.
- Provider and model.
- Prompt template ID and version.
- Operation type.
- Start and completion time.
- Duration.
- Status.
- Retry count.
- Token usage.
- Cost.
- Correlation ID.
- Policy decision.
- Tool references.

Sensitive prompt and response data must be handled under explicit privacy and retention policies.

## 11.3 Three distinct concerns

**Observability:** What happened and when?

**Explainability:** Why was an action or route selected?

**Auditability:** Who initiated and authorized the operation?

These must not be collapsed into application logging.

---

# 12. Cost Management and FinOps

Cost is a first-class platform concern.

## 12.1 Metering dimensions

- Input tokens.
- Output tokens.
- Cached tokens.
- Embeddings.
- Vector queries.
- Model calls.
- Tool calls.
- Execution duration.
- Workflow runs.
- Retries.
- Integration API calls.
- Storage.
- Compute resources.

## 12.2 Cost attribution

Costs must be attributable to:

- Platform.
- Tenant.
- Project.
- User.
- Agent.
- Workflow.
- Execution.
- Model provider.

## 12.3 Budget controls

Support:

- Soft budgets.
- Hard budgets.
- Alerts.
- Execution admission controls.
- Token limits.
- Concurrency limits.
- Tenant quotas.

Budgets must be checked during execution, not only after completion.

## 12.4 Cost accuracy

Maintain separate records for:

1. Raw usage.
2. Estimated cost.
3. Pricing version.
4. Reconciled provider invoice cost.

Do not treat estimated token-based cost as a confirmed provider invoice amount.

---

# 13. Testing Strategy

The platform must use multiple testing levels.

## 13.1 Unit tests

Test:

- Domain rules.
- Definition parsing.
- Validation.
- Registry behavior.
- Routing.
- Policy decisions.
- Cost calculations.
- State transitions.

## 13.2 Contract tests

Validate that implementations satisfy technology-independent interfaces.

Examples:

- Framework adapter contract.
- Model provider contract.
- Storage contract.
- Messaging contract.
- Tool execution contract.

## 13.3 Integration tests

Test:

- PostgreSQL.
- Redis.
- RabbitMQ.
- Object storage.
- Model gateway.
- Integration gateway.

## 13.4 End-to-end tests

Test complete workflows:

- Create an agent.
- Activate an agent.
- Start execution.
- Monitor execution.
- Cancel execution.
- Retrieve output.
- Inspect trace.
- Inspect cost.

## 13.5 Security tests

Include:

- Tenant isolation.
- Unauthorized model access.
- Unauthorized tool access.
- Prompt injection.
- Malicious tool arguments.
- Credential leakage.
- Cross-tenant artifact access.
- Replay and duplicate message handling.
- Approval invalidation.
- Privilege escalation.

## 13.6 Performance tests

Measure:

- API throughput.
- Execution throughput.
- Queue latency.
- Worker utilization.
- Model latency.
- Tool latency.
- Database load.
- Concurrent tenant behavior.

---

# 14. Portability and Rebuild Requirements

This section is especially important when another team rebuilds Agent Harness using another programming language.

## 14.1 What must remain unchanged

The following are architectural invariants:

1. Agent definition semantics.
2. Agent lifecycle.
3. Execution context.
4. Normalized execution result.
5. Framework adapter boundary.
6. Model client contract.
7. Tool execution security boundary.
8. Workflow semantics.
9. Tenant isolation.
10. Authorization behavior.
11. Audit event semantics.
12. Usage metering semantics.
13. Cost attribution.
14. Message delivery semantics.
15. API behavior.

## 14.2 What can change

The following are replaceable implementation choices:

- Programming language.
- Web framework.
- ORM.
- Agent framework.
- Model SDK.
- Database driver.
- Message broker.
- Cache technology.
- Object storage provider.
- Dependency injection framework.
- Deployment platform.
- UI framework.

A technology replacement must preserve the relevant contract and non-functional requirements.

## 14.3 Language mapping examples

| Architecture concept | Python | Java | C# | Go |
|---|---|---|---|---|
| Domain contract | Protocol / Pydantic | Interface / Record | Interface / Record | Interface / Struct |
| Validation | Pydantic / jsonschema | Bean Validation | FluentValidation | Struct validation |
| API | FastAPI | Spring Boot | ASP.NET Core | Gin / Echo |
| Async execution | asyncio | CompletableFuture / Virtual Threads | Task / async | Goroutines |
| Dependency injection | FastAPI / DI container | Spring DI | Built-in DI | Wire / manual DI |
| ORM | SQLAlchemy | Hibernate | EF Core | GORM |
| Messaging | aio-pika | AMQP client | RabbitMQ client | AMQP client |
| Testing | pytest | JUnit | xUnit | testing package |

These are examples, not mandatory choices.

## 14.4 Rebuild acceptance criteria

An alternative implementation is architecturally equivalent only when it demonstrates:

- Equivalent agent lifecycle behavior.
- Equivalent model access policy.
- Equivalent tool authorization.
- Equivalent tenant isolation.
- Equivalent execution status transitions.
- Equivalent cancellation semantics.
- Equivalent audit records.
- Equivalent usage attribution.
- Equivalent API behavior.
- Equivalent security controls.
- Equivalent failure handling.

Matching class names or folder structures is not sufficient.

Behavioral and security equivalence is the objective.

---

# 15. Future Build Roadmap

The following milestones extend the foundation established in BUILD-01 through BUILD-11.

## BUILD-12 — Tool Registry and Tool Execution Gateway

- Tool catalog.
- Tool definitions.
- Tool schemas.
- Tool authorization.
- Argument validation.
- Execution gateway.
- Tool result normalization.
- Audit events.
- Rate limits.
- Human approval integration.

## BUILD-13 — Distributed Worker Execution

- Worker process.
- Message consumers.
- Execution dispatch.
- Worker lifecycle.
- Idempotency.
- Retry policies.
- Dead-letter handling.
- Cancellation coordination.
- Worker health.

## BUILD-14 — Durable Execution State and Checkpointing

- Durable execution records.
- State transitions.
- Checkpoint persistence.
- Recovery after worker failure.
- Execution resumption.
- Workflow versioning.
- Concurrency control.

## BUILD-15 — Workflow Engine Foundation

- Workflow definition.
- Workflow graph.
- Sequential activities.
- Conditional routing.
- Parallel activities.
- Agent handoffs.
- Failure handling.
- Workflow execution state.

## BUILD-16 — Human Approval and Governance

- Approval requests.
- Approval policies.
- Approver authorization.
- Approval expiry.
- Operation-bound approvals.
- Reapproval after changes.
- Audit records.

## BUILD-17 — Enterprise Integration Layer

- Connector registry.
- Credential broker.
- MCP integration.
- REST integration.
- Enterprise authorization.
- Integration policies.
- Connector lifecycle.
- External-system audit.

## BUILD-18 — Observability and Trace Explorer

- OpenTelemetry.
- Trace propagation.
- Execution event model.
- Structured decision explanations.
- Trace storage.
- Trace UI.
- Audit integration.
- Sensitive-data redaction.

## BUILD-19 — Usage Metering and FinOps

- Durable usage collection.
- Pricing catalog.
- Pricing versioning.
- Cost attribution.
- Tenant budgets.
- Quotas.
- Alerts.
- Cost dashboards.
- Reconciliation.

## BUILD-20 — Guardrails and Governance

- Policy administration.
- Policy decision point.
- Policy enforcement point.
- Input guardrails.
- Output guardrails.
- Tool policies.
- Data classification.
- Prompt injection defenses.
- Policy versioning.

## BUILD-21 — Evaluation and Continuous Improvement

- Evaluation datasets.
- Agent evaluation.
- Workflow evaluation.
- Security evaluation.
- Regression tests.
- LLM-as-judge with calibration.
- Human evaluation.
- Candidate improvement workflows.
- Controlled deployment and rollback.

## BUILD-22 — Frontend Platform Modules

- Dashboard.
- Agent Catalog.
- Agent Designer.
- Workflow Designer.
- Execution Monitor.
- Tool Catalog.
- Integration Management.
- Trace Explorer.
- Governance Center.
- Cost and FinOps.
- Evaluation Center.
- Platform Administration.

## BUILD-23 — Production Hardening

- High availability.
- Disaster recovery.
- Backup and restore.
- Capacity planning.
- Performance testing.
- Security testing.
- Network isolation.
- Secrets management.
- Deployment automation.
- Monitoring and alerting.
- Operational runbooks.

## BUILD-24 — Azure Deployment

- Azure architecture.
- Container hosting.
- Managed PostgreSQL.
- Azure Service Bus.
- Azure Blob Storage.
- Azure Key Vault.
- Entra ID.
- Azure Monitor.
- Networking and private endpoints.
- Terraform.
- CI/CD.
- Environment promotion.

---

# 16. Definition of Platform Completion

Agent Harness should not be considered production-ready merely because agents can invoke an LLM.

Production readiness requires evidence that the platform can:

1. Register and version agents.
2. Execute agents through controlled runtimes.
3. Support multiple execution frameworks.
4. Support multiple model providers.
5. Securely execute authorized tools.
6. Orchestrate multi-agent workflows.
7. Recover from worker failures.
8. Enforce tenant isolation.
9. Enforce governance and human approval.
10. Trace and audit execution.
11. Measure usage and cost.
12. Evaluate agent quality and security.
13. Scale independently across execution components.
14. Operate with documented backup and recovery procedures.
15. Support enterprise integration without bypassing platform security.

---

# 17. Engineering Rules for All Contributors

These rules apply regardless of programming language.

1. Preserve architectural boundaries.
2. Do not import framework-specific types into the core.
3. Do not bypass the LLM Gateway.
4. Do not bypass the Tool Execution Gateway.
5. Never trust an agent definition to grant permissions.
6. Never trust tenant identifiers supplied by an untrusted client.
7. Never expose credentials to agents.
8. Never log secrets or unrestricted sensitive content.
9. Do not expose hidden chain-of-thought.
10. Do not execute long workflows in API request handlers.
11. Make asynchronous operations idempotent.
12. Use durable persistence for business-critical execution state.
13. Use explicit transaction boundaries.
14. Version agent definitions and workflow definitions.
15. Validate all external inputs and tool outputs.
16. Fail closed for protected operations when policy cannot be established.
17. Use structured error contracts.
18. Add tests with every implementation.
19. Document significant architectural decisions.
20. Do not mark a build milestone complete without validating its acceptance criteria.

---

# 18. How to Use This Handbook

A team rebuilding Agent Harness should follow this sequence:

1. Read the product and domain concepts.
2. Understand the six architectural layers.
3. Review the architectural decisions.
4. Define language-independent interfaces.
5. Establish the local infrastructure.
6. Implement the core domain.
7. Implement adapters.
8. Implement security boundaries.
9. Implement distributed execution.
10. Add governance, observability and FinOps.
11. Build the presentation layer.
12. Perform production-readiness validation.

The implementation language may change. The platform's domain contracts, security invariants and architectural boundaries must not.

**Final architectural principle:**

Agent Harness is a reusable enterprise execution and governance foundation. Agent frameworks, LLM providers, tools, connectors and programming languages are replaceable implementations around a stable platform core.
