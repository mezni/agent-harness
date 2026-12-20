# Agent Harness — Architecture Decision Records

**Version:** 1.0  
**Status:** Active  
**Purpose:** Record architectural decisions, their rationale, alternatives and consequences.

## 1. ADR Governance

Each Architecture Decision Record (ADR) describes:

- Identifier.
- Title.
- Status.
- Context.
- Decision.
- Alternatives.
- Consequences.
- Constraints.

### ADR status

- PROPOSED: Under evaluation.
- ACCEPTED: Approved architecture decision.
- SUPERSEDED: Replaced by another ADR.
- DEPRECATED: No longer recommended.

New decisions must be added rather than silently modifying historical decisions.

---

## ADR-001 — Framework-independent Agent Core

**Status:** ACCEPTED

### Context

The agent ecosystem evolves rapidly. Depending directly on a single framework creates vendor and framework lock-in.

### Decision

The Agent Harness core defines framework-independent execution contracts.

Framework-specific implementations are provided through adapters.

### Alternatives

- Build the platform directly around LangGraph.
- Build separate platform implementations for each framework.
- Use a common core with framework adapters.

### Consequences

Positive:
- Framework replacement is easier.
- Domain logic remains stable.
- Multiple framework implementations are possible.

Negative:
- Adapter contracts require careful design.
- Some framework-specific capabilities need normalization.

### Constraints

Core and domain modules must not import framework-specific types.

---

## ADR-002 — Initial Agent Framework: LangGraph

**Status:** ACCEPTED

### Context

The platform requires an execution framework for graph-based agent execution.

### Decision

LangGraph is the initial execution framework.

### Alternatives

- Microsoft Agent Framework.
- Custom execution engine.
- Other agent frameworks.

### Consequences

Positive:
- Provides graph-based execution.
- Supports stateful agent flows.
- Establishes a concrete first adapter.

Negative:
- Framework-specific state and checkpoint behavior must remain isolated.
- Future framework adapters require their own implementations.

### Constraints

LangGraph is not the platform's domain model or workflow persistence authority.

---

## ADR-003 — Future Framework Adapter Support

**Status:** ACCEPTED

### Context

The platform must remain extensible as frameworks evolve.

### Decision

Support future framework adapters through the common execution contract.

Microsoft Agent Framework is a planned candidate.

### Consequences

- Framework implementations can evolve independently.
- Execution engine identity and version must be recorded.
- Running executions must not silently switch checkpoint engines.

### Constraints

Do not mix framework-specific checkpoint formats in an active execution.

---

## ADR-004 — Declarative Agent Definitions

**Status:** ACCEPTED

### Context

Agent definitions must be versionable, understandable and manageable independently of runtime implementation.

### Decision

Start with Markdown files containing YAML frontmatter.

### Alternatives

- Database-only definitions.
- JSON files.
- YAML-only files.
- Executable Python agent classes.

### Consequences

Positive:
- Human-readable.
- Source-control friendly.
- Easy to review.

Negative:
- Parsing and validation are required.
- Versioning and lifecycle management must be explicit.

### Constraints

Definitions must not contain executable code or credentials.

Agent definitions cannot grant themselves permissions.

---

## ADR-005 — Python as Initial Backend Language

**Status:** ACCEPTED

### Context

The platform requires integration with agent frameworks, LLM providers and MCP ecosystems.

### Decision

Use Python for the initial backend.

### Alternatives

- Java.
- C#.
- Go.
- Rust.
- Multiple backend languages.

### Consequences

Positive:
- Strong AI ecosystem.
- Mature asynchronous programming.
- Broad provider and integration support.

Negative:
- Runtime performance and concurrency must be measured.
- Type and runtime validation require disciplined engineering.

### Constraints

The architecture must not become Python-specific.

---

## ADR-006 — Separate Frontend and Backend

**Status:** ACCEPTED

### Context

The platform requires independent user-interface and execution services.

### Decision

Use a separate React/TypeScript frontend and Python backend.

### Consequences

- Independent deployment.
- Typed API contracts.
- Separate frontend and backend testing.
- Clear API security boundary.

### Constraints

Frontend must never connect directly to model providers or enterprise integration credentials.

---

## ADR-007 — Asynchronous Execution

**Status:** ACCEPTED

### Context

Agent executions may involve long-running model calls and external integrations.

### Decision

Use asynchronous execution and independently scalable workers.

### Consequences

- Better API responsiveness.
- Independent worker scaling.
- Additional requirements for message delivery, persistence and recovery.

### Constraints

Long-running workflows must not run inside API request handlers.

---

## ADR-008 — PostgreSQL as Primary Metadata Store

**Status:** ACCEPTED

### Context

The platform requires relational persistence for tenants, users, agents, executions, policies and usage.

### Decision

Use PostgreSQL.

### Alternatives

- MySQL.
- SQL Server.
- Document databases.
- Distributed databases.

### Consequences

- Relational integrity.
- Transactions.
- JSON support.
- Strong ecosystem.

### Constraints

Database access must be abstracted through repositories or persistence interfaces where appropriate.

---

## ADR-009 — Redis for Cache and Transient Coordination

**Status:** ACCEPTED

### Context

The platform requires fast transient coordination and caching.

### Decision

Use Redis.

### Consequences

- Efficient cache operations.
- Transient coordination.
- Additional operational dependency.

### Constraints

Redis must not be the only durable store for execution state.

---

## ADR-010 — RabbitMQ as Initial Message Broker

**Status:** ACCEPTED

### Context

The platform requires asynchronous execution dispatch.

### Decision

Use RabbitMQ initially.

Azure Service Bus is a possible future deployment implementation.

### Consequences

- Decoupled execution.
- Worker scaling.
- Message delivery and retry complexity.

### Constraints

Messaging must use an abstraction and assume at-least-once delivery.

Consumers must be idempotent.

---

## ADR-011 — S3-Compatible Object Storage

**Status:** ACCEPTED

### Context

Execution outputs and artifacts may be large and should not be stored directly in relational database records.

### Decision

Use S3-compatible object storage.

RustFS is the initial local implementation.

### Alternatives

- Azure Blob Storage.
- Amazon S3.
- MinIO.
- Filesystem storage.

### Consequences

- Portable storage interface.
- Object-based artifact handling.
- Separate persistence and lifecycle management.

### Constraints

Private objects, short-lived presigned URLs, tenant namespaces and controlled access are mandatory.

---

## ADR-012 — OIDC Authentication

**Status:** ACCEPTED

### Context

Enterprise identity integration requires standard authentication protocols.

### Decision

Use OIDC-compatible authentication.

Microsoft Entra ID is a target integration.

### Consequences

- Standards-based authentication.
- External identity provider support.
- Centralized identity lifecycle.

### Constraints

Token authentication and platform authorization remain separate.

---

## ADR-013 — RBAC and ABAC Authorization

**Status:** ACCEPTED

### Context

Enterprise operations require role-based and resource-context authorization.

### Decision

Start with RBAC and evolve toward RBAC plus ABAC.

### Consequences

- Clear role-based permissions.
- Context-sensitive authorization.
- Additional policy complexity.

### Constraints

Default deny, tenant isolation and least privilege are mandatory.

---

## ADR-014 — Centralized LLM Gateway

**Status:** ACCEPTED

### Context

Direct model-provider integration inside agents creates credential, governance and portability problems.

### Decision

All model requests must pass through a centralized LLM Gateway.

### Responsibilities

- Provider abstraction.
- Model catalog.
- Routing.
- Credentials.
- Model policy.
- Usage metering.
- Cost.
- Resilience.
- Observability.

### Consequences

Positive:
- Provider independence.
- Centralized controls.
- Consistent usage measurement.

Negative:
- Gateway becomes a critical platform component.
- Requires availability, scaling and resilience engineering.

### Constraints

No direct provider credential management inside agents or framework adapters.

---

## ADR-015 — Centralized Tool Execution Gateway

**Status:** ACCEPTED

### Context

Agents need external capabilities but must not bypass enterprise security.

### Decision

All tool execution passes through the Tool Execution Gateway.

### Responsibilities

- Tool registration.
- Discovery.
- Authorization.
- Argument validation.
- Execution.
- Audit.
- Result normalization.

### Consequences

- Consistent security.
- Centralized observability.
- Additional execution hop.

### Constraints

Declaring a tool does not grant permission.

---

## ADR-016 — Separate Enterprise Integration Layer

**Status:** ACCEPTED

### Context

Enterprise connectivity involves credentials, authorization, protocols and external-system-specific logic.

### Decision

Create an independent Enterprise Integration Layer.

### Consequences

- Cleaner domain boundaries.
- Reusable connectors.
- Centralized credentials.
- Independent connector lifecycle.

### Constraints

Agents must not directly manage enterprise credentials or unrestricted external connections.

---

## ADR-017 — MCP as an Integration Protocol

**Status:** ACCEPTED

### Context

The platform needs standardized tool and resource integration.

### Decision

Use MCP where appropriate for tool, resource and prompt interoperability.

### Consequences

- Standardized integration contracts.
- Reusable MCP-compatible services.
- Additional protocol and security considerations.

### Constraints

MCP is not the platform authorization boundary.

The Tool Execution Gateway remains responsible for authorization and execution controls.

---

## ADR-018 — Local-first Development

**Status:** ACCEPTED

### Context

Cloud deployment before validating the core foundation increases complexity and cost.

### Decision

Build and test locally using Docker Compose first.

Azure deployment follows after core architecture and operations are validated.

### Consequences

- Lower initial infrastructure complexity.
- Reproducible local environment.
- Earlier integration testing.

### Constraints

Avoid local-only architectural assumptions that prevent enterprise deployment.

---

## ADR-019 — OpenTelemetry for Observability

**Status:** ACCEPTED

### Context

Agent execution crosses multiple services and external boundaries.

### Decision

Use OpenTelemetry for distributed tracing and telemetry instrumentation.

### Consequences

- Correlated execution traces.
- Vendor-neutral instrumentation.
- Additional telemetry infrastructure.

### Constraints

Sensitive data must be redacted.

Hidden chain-of-thought must never be exposed as observability data.

---

## ADR-020 — No Hidden Chain-of-Thought Exposure

**Status:** ACCEPTED

### Context

The platform requires explainability and auditability without exposing hidden model reasoning.

### Decision

Provide structured decision explanations instead.

### Examples

- Selected tool and reason code.
- Policy evaluation.
- Evidence references.
- Execution events.
- Validation outcomes.
- Routing decisions.

### Consequences

- Safer observability.
- More structured audit records.
- Requires explicit event design.

### Constraints

Do not capture or expose hidden chain-of-thought.

---

## ADR-021 — Durable Execution State

**Status:** ACCEPTED

### Context

Long-running workflows must survive worker crashes and process restarts.

### Decision

Persist execution state and checkpoints durably.

PostgreSQL is the initial metadata persistence choice.

Large checkpoint artifacts may use object storage where appropriate.

### Consequences

- Recovery and resumption.
- More complex state management.
- Requires checkpoint versioning.

### Constraints

Framework checkpoint data must remain associated with its engine and version.

---

## ADR-022 — At-Least-Once Messaging

**Status:** ACCEPTED

### Context

Distributed message delivery cannot assume that every message will be processed exactly once.

### Decision

Design consumers for at-least-once delivery.

### Consequences

- Reliable message processing.
- Idempotency requirements.
- Duplicate detection.

### Constraints

External operations must use idempotency keys or equivalent protections where supported.

---

## ADR-023 — Human Approval for High-Risk Operations

**Status:** ACCEPTED

### Context

Some agent operations can modify source code, infrastructure, business records or production systems.

### Decision

High-risk actions require human approval according to policy.

### Consequences

- Stronger operational governance.
- Additional workflow states.
- Approval lifecycle management.

### Constraints

Approvals must bind to the exact action, resource, relevant version and expiry.

An approval for an earlier version must not authorize a modified operation.

---

## ADR-024 — Usage and Cost as First-Class Platform Capabilities

**Status:** ACCEPTED

### Context

LLM and tool usage can create significant operational costs.

### Decision

Implement centralized usage metering and cost attribution.

### Consequences

- Tenant cost visibility.
- Budget enforcement.
- Model optimization.
- Financial accountability.

### Constraints

Raw usage and calculated cost must remain separate.

Pricing must be versioned.

---

## ADR-025 — Controlled Agent Improvement

**Status:** ACCEPTED

### Context

Agents must improve through evaluation and controlled iteration.

Unrestricted self-modification introduces security and reliability risks.

### Decision

Use an evaluation-driven improvement process.

### Process

1. Detect quality or reliability issue.
2. Evaluate execution traces.
3. Generate improvement recommendation.
4. Create candidate agent version.
5. Run regression and security tests.
6. Review results.
7. Obtain approval.
8. Deploy through controlled release.
9. Monitor and roll back if necessary.

### Constraints

Agents cannot autonomously change production security policies, permissions or platform instructions.

---

## ADR-026 — Azure as Future Enterprise Deployment Target

**Status:** ACCEPTED

### Context

The platform requires an enterprise deployment path.

### Decision

Azure is the intended initial enterprise deployment target after local development and validation.

### Candidate services

- Azure Container Apps or another appropriate container platform.
- Azure Database for PostgreSQL.
- Azure Service Bus.
- Azure Blob Storage.
- Azure Key Vault.
- Microsoft Entra ID.
- Azure Monitor.
- Terraform.

### Consequences

- Enterprise identity integration.
- Managed infrastructure.
- Cloud operational capabilities.

### Constraints

Do not introduce unnecessary Azure-specific dependencies into the core.

The final hosting architecture must be validated against workload, availability, network and cost requirements.

---

# 3. Decision Review Rules

Review an ADR when:

- A technology is replaced.
- A platform boundary changes.
- A security model changes.
- A new execution framework is introduced.
- A new persistence mechanism is introduced.
- A major scalability requirement emerges.
- An architectural constraint becomes invalid.

A superseded decision must reference the ADR that replaces it.

Historical decisions must remain traceable.

# 4. Future ADR Topics

The following decisions should be documented as the platform evolves:

- Workflow orchestration engine selection.
- Durable execution and checkpoint architecture.
- API versioning.
- Event schema versioning.
- Multi-region deployment.
- Data residency.
- Secrets and credential broker implementation.
- Model routing and fallback policy.
- Distributed rate limiting.
- Policy engine selection.
- Audit immutability.
- Tenant isolation strategy.
- Disaster recovery objectives.
- Evaluation platform architecture.
- Deployment and release strategy.

# 5. Architectural Governance Principle

Architecture decisions must be explicit, reviewable and traceable.

Implementation convenience must not silently override established platform security boundaries or architectural contracts.
