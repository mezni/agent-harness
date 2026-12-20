# Changelog

All notable changes to Agent Harness are documented in this file.

This changelog records the evolution of the product, architecture, engineering foundations, security model, operational capabilities, and development documentation.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

Versioning is intended to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

#### Product definition and vision

- Defined Agent Harness as an enterprise-grade Agent Execution Platform.
- Established the platform vision around building, registering, executing, orchestrating, governing, monitoring, and improving AI agents.
- Defined the platform as an execution and governance foundation rather than a chatbot application.
- Established support for multiple business and technical domains, including:
  - Software Engineering.
  - Solution and Enterprise Architecture.
  - Business Intelligence.
  - Data Engineering.
  - Cloud and DevOps.
- Defined the distinction between configuration-driven agent definitions and code-driven execution capabilities.
- Established reusable agent execution as a core platform capability.
- Defined the principles of extensibility, framework independence, security, governance, observability, and enterprise integration.

#### Architecture and technical foundations

- Defined the six-layer logical architecture:
  - Presentation Layer.
  - Control Plane.
  - Agent Harness Core.
  - Execution Infrastructure.
  - Enterprise Integration Layer.
  - Enterprise Systems.
- Established component boundaries and responsibilities.
- Defined the separation between the control plane and execution data plane.
- Defined the framework-independent Agent Core approach.
- Established the adapter-based integration strategy for agent execution frameworks.
- Selected LangGraph as the initial agent execution framework behind a platform-owned adapter.
- Defined the future possibility of integrating Microsoft Agent Framework through an independent adapter.
- Established the principle that framework-specific dependencies must not leak into core domain contracts.
- Defined declarative agent definitions using Markdown and YAML.
- Defined agent lifecycle, registry, execution context, and execution result concepts.
- Defined the distinction between agent definitions, agent runtime, workflow orchestration, and tool execution.
- Defined the initial Python-based backend architecture.
- Established the initial React and TypeScript frontend architecture.
- Defined the platform API boundary between frontend and backend.
- Defined asynchronous execution as the preferred model for long-running agent workloads.

#### Agent execution and orchestration

- Defined the Agent Executor contract.
- Defined the Agent Framework Adapter contract.
- Defined framework-independent execution context and result contracts.
- Established agent definition validation and lifecycle management concepts.
- Defined execution identifiers, correlation identifiers, agent versions, and execution status.
- Established the principle that agent capabilities and tool declarations do not independently grant authorization.
- Defined the separation between agent execution and workflow orchestration.
- Established the requirement for execution limits, timeout handling, cancellation, and controlled retries.
- Defined the use of durable execution state and checkpointing for long-running workflows.
- Defined the future distributed worker execution model.
- Established at-least-once message delivery as an architectural consideration, with idempotency controls for side effects.

#### LLM Gateway and model access

- Defined a centralized LLM Gateway to mediate model-provider access.
- Established provider abstraction and model catalog concepts.
- Defined model selection and routing responsibilities.
- Established a credential boundary between agents and model providers.
- Defined normalized model request and response contracts.
- Established tenant-aware model access policies and default-deny authorization.
- Defined token usage collection and model cost calculation responsibilities.
- Defined provider resilience requirements, including bounded retries, timeouts, and circuit breakers.
- Established the use of fake model providers for deterministic development and testing.
- Defined the integration boundary between LangGraph execution and the LLM Gateway.

#### Tool execution and enterprise integration

- Defined a centralized Tool Registry.
- Established the Tool Execution Gateway as the controlled execution boundary for agent tools.
- Defined the Enterprise Integration Layer as an independent platform component.
- Established separation between agent reasoning and enterprise system connectivity.
- Defined controlled integration with external APIs and enterprise services.
- Established Model Context Protocol (MCP) as an integration capability.
- Defined the need for independent tool authorization, input validation, output handling, and auditability.
- Established that agents must not directly access unrestricted enterprise credentials or systems.
- Defined API gateway, routing, traffic management, and edge security architecture.
- Documented enterprise ecosystem discovery and integration requirements for client onboarding.

#### Identity, security, and governance

- Established security by design as a platform-wide principle.
- Defined Zero Trust, least privilege, defense in depth, and default-deny authorization.
- Defined the initial identity model for human, service, agent, and execution identities.
- Established OpenID Connect (OIDC) as the authentication integration standard.
- Defined role-based access control (RBAC) and attribute-based access control (ABAC) responsibilities.
- Defined tenant isolation as a mandatory security boundary.
- Established centralized policy enforcement independent of agent reasoning.
- Defined Policy Decision Point (PDP), Policy Enforcement Point (PEP), and Policy Administration Point (PAP) responsibilities.
- Defined security requirements for agent definitions, tools, capabilities, model access, data, MCP, workflows, and enterprise integrations.
- Established prompt injection and untrusted external content as explicit security concerns.
- Defined human approval requirements for high-risk operations.
- Established approval binding to the exact operation, resource, version, and relevant commit SHA.
- Defined approval expiry, authorization revalidation, and protection against time-of-check/time-of-use (TOCTOU) issues.
- Established that agents cannot autonomously change production permissions, security guardrails, or deployment configuration.
- Defined security audit and policy evaluation requirements.

#### Human approval and workflow governance

- Defined human-in-the-loop approval capabilities.
- Established workflow approval and governance responsibilities.
- Defined approval-related workflow states and transitions.
- Established the distinction between approval and actual execution or merge.
- Defined the requirement to invalidate approval when the underlying operation or commit changes.
- Established human authority over high-impact production actions.
- Defined the need for approval evidence and auditable decisions.

#### Observability and explainability

- Defined the platform observability architecture around OpenTelemetry.
- Established distributed tracing across workflows, agents, LLM calls, tool calls, and human approvals.
- Defined execution correlation and trace hierarchy.
- Established structured execution events, metrics, logs, and audit records.
- Defined the Trace Explorer as a frontend capability.
- Established the distinction between observability, explainability, and auditability.
- Defined structured decision explanations, reason codes, policy results, and evidence references.
- Established that hidden chain-of-thought must not be exposed as an observability feature.
- Defined sensitive-data redaction, tenant-isolated trace access, retention, and audit protection requirements.

#### FinOps and usage management

- Defined a platform-wide usage metering and cost management capability.
- Established collection of model tokens, model calls, tool calls, workflow executions, retries, infrastructure usage, and integration consumption.
- Defined a versioned pricing model for cost calculations.
- Established cost allocation across tenants, projects, agents, workflows, and users.
- Defined budget and quota management responsibilities.
- Established soft and hard budget limits and execution admission controls.
- Defined cost visibility and optimization capabilities.
- Established the distinction between estimated costs and reconciled provider or infrastructure costs.

#### Evaluation and continuous improvement

- Defined an evaluation framework for agent quality, reliability, security, and efficiency.
- Established evaluation at agent, model call, tool call, workflow, and business outcome levels.
- Defined deterministic, reference-based, human, simulation, regression, and LLM-as-judge evaluation methods.
- Established versioned evaluation datasets, including baseline, regression, adversarial, and edge-case datasets.
- Defined controlled improvement workflows.
- Established candidate evaluation, comparison, human review, staging, canary, monitoring, and rollback concepts.
- Defined restrictions on autonomous changes to production guardrails, permissions, and deployment configuration.

#### Resilience, performance, and scalability

- Defined platform resilience and fault-tolerance architecture.
- Established timeout, retry, circuit breaker, backpressure, cancellation, and graceful degradation requirements.
- Defined capacity planning and performance considerations.
- Established independent scaling of API services, execution workers, and integration workers.
- Defined an incremental evolution from a modular local deployment to distributed enterprise deployment.
- Established the principle that Kubernetes and additional infrastructure complexity should be introduced when justified by operational requirements.

#### Development and implementation foundations

- Defined the initial monorepo structure for backend, frontend, database, infrastructure, documentation, scripts, and tests.
- Established Docker Compose as the local development infrastructure approach.
- Defined local infrastructure services:
  - PostgreSQL.
  - Redis.
  - RabbitMQ.
  - RustFS-compatible S3 object storage.
- Established Python 3.12, FastAPI, and uv as the backend technology baseline.
- Established React, TypeScript, Vite, and pnpm as the frontend technology baseline.
- Defined asynchronous SQLAlchemy persistence and Alembic migration responsibilities.
- Defined Redis and RabbitMQ integration boundaries.
- Defined an S3-compatible object storage abstraction.
- Defined OIDC authentication and initial authorization foundations.
- Established the initial framework-independent Agent Core contracts.
- Defined the initial declarative agent registry and definition validation approach.
- Established fake-provider testing as a development strategy for model integration.
- Defined the initial backend, frontend, infrastructure, and testing conventions.

#### Development roadmap and architecture governance

- Defined an incremental BUILD roadmap covering repository initialization through production deployment.
- Established implementation workstreams for:
  - Repository and infrastructure foundations.
  - Backend and frontend foundations.
  - Persistence and messaging.
  - Authentication and authorization.
  - Agent Core and framework adapters.
  - LLM Gateway.
  - Tool execution and enterprise integrations.
  - Distributed execution and durable state.
  - Workflow governance and approvals.
  - Observability and FinOps.
  - Guardrails and evaluation.
  - Production hardening and Azure deployment.
- Defined technology-independent architecture and build guidance to support implementation using alternative programming languages.
- Established architecture decision records as the mechanism for recording significant technical decisions.

#### Documentation

- Added product and platform architecture documentation covering the product vision, architecture, component boundaries, and technology direction.
- Defined security and governance documentation covering identity, authorization, tenant isolation, agent security, and policy enforcement.
- Defined operational documentation covering resilience, fault tolerance, capacity planning, performance, and scalability.
- Defined enterprise integration documentation covering ecosystem discovery, API gateway architecture, integration boundaries, and edge security.
- Defined frontend implementation documentation covering authentication, authorization, tenant context, API integration, security, testing, quality, performance, accessibility, and browser compatibility.
- Defined agent and workflow management documentation.
- Defined human approval and task governance documentation.
- Defined observability and monitoring dashboard documentation.
- Defined the development handbook, build roadmap, and architecture decision record set.
- Defined technical and client-facing presentation materials.

#### Presentations and client enablement

- Prepared the structure for a French-language Agent Harness project presentation.
- Prepared the structure for a French technical presentation covering architecture concepts and decisions.
- Defined a client information-system discovery and integration workshop.
- Prepared the structure for a presentation covering the billing feature development workflow.
- Prepared the structure for a presentation covering Azure deployment, GitHub Copilot, and capacity planning.
- Defined the information required from clients to integrate Agent Harness with their enterprise ecosystems.

### Changed

- Established a framework-independent platform architecture rather than coupling the product to one agent framework.
- Separated agent definitions from runtime implementation.
- Separated the LLM Gateway from agent orchestration and tool execution.
- Separated the Enterprise Integration Layer from agent reasoning.
- Established the control plane and execution data plane as distinct architectural responsibilities.
- Established local-first development with Azure as the future enterprise deployment target.
- Defined a modular initial deployment before introducing additional distributed infrastructure complexity.

### Deprecated

- No formally deprecated platform capabilities recorded.

### Removed

- No formally removed platform capabilities recorded.

### Fixed

- No formally recorded release bug fixes yet.

### Security

- Defined security boundaries for identity, tenant isolation, model access, tool execution, workflow approvals, enterprise integration, and audit.
- Established default-deny policy enforcement and least-privilege access.
- Defined protections against prompt injection, unauthorized tool execution, credential exposure, and cross-tenant access.
- Established human authorization requirements for high-risk operations.

---

## Release history

No formally versioned releases have been published yet.

[Unreleased]: https://github.com/REPLACE_WITH_ORGANIZATION/REPLACE_WITH_REPOSITORY/compare/HEAD
