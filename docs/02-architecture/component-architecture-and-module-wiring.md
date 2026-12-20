# Foundry — Component Architecture and Module Wiring

**Document type:** Software Architecture — Component View  
**Architecture level:** Application and Platform  
**Status:** Architecture baseline  
**Scope:** Backend, frontend, execution infrastructure, integrations, and enterprise systems

---

## 1. Purpose

This document describes how Foundry's software components are organized and connected.

It answers five architectural questions:

1. What are the main modules and services?
2. Which component owns each responsibility?
3. How do components communicate?
4. Which interfaces define the boundaries between components?
5. Which dependencies are permitted or prohibited?

The objective is to establish a clear component architecture that supports modular development, framework independence, enterprise integration, security, scalability, and long-term maintainability.

## 2. Architectural principles

The component architecture follows these principles:

| Principle | Architectural implication |
|---|---|
| Separation of concerns | Each module owns a specific business or technical responsibility. |
| Dependency inversion | Modules depend on contracts, not infrastructure implementations. |
| Framework independence | Agent domain logic does not depend on LangGraph or another execution framework. |
| Centralized governance | Authorization, approvals, and policy enforcement are platform services. |
| Controlled integration | Agents access external systems through approved gateways and adapters. |
| Multi-tenancy | Tenant context is propagated and enforced across service boundaries. |
| Asynchronous execution | Long-running agent executions are handled by distributed workers. |
| Observability by design | Execution, integration, and governance activities produce telemetry and audit events. |
| Replaceable infrastructure | Database, messaging, storage, and provider implementations can evolve independently. |

## 3. System context

Foundry operates between users, enterprise applications, AI providers, and organizational information systems.

```mermaid
flowchart TB
    USER[Users and Administrators]
    CLIENT[Enterprise Applications]
    PROVIDERS[AI Model Providers]
    SYSTEMS[Enterprise Systems]

    subgraph FOUNDRY[Foundry Platform]
        FE[Frontend Application]
        API[Backend API]
        CONTROL[Control Plane]
        CORE[Agent Harness Core]
        EXEC[Execution Infrastructure]
        INTEGRATION[Enterprise Integration Layer]
        GOV[Governance and Security]
        DATA[Platform Data Services]
    end

    USER --> FE
    CLIENT --> API
    FE --> API

    API --> CONTROL
    CONTROL --> CORE
    CORE --> EXEC
    CORE --> GOV
    CORE --> DATA

    EXEC --> INTEGRATION
    INTEGRATION --> SYSTEMS

    CORE --> PROVIDERS
```

### External actors

- **Users:** create projects, define agents, initiate executions, and review results.
- **Administrators:** configure platform policies, integrations, credentials, and governance.
- **Enterprise applications:** consume Foundry capabilities through APIs.
- **AI providers:** supply model inference capabilities.
- **Enterprise systems:** provide business data and operational capabilities.

## 4. High-level component diagram

The following diagram describes the main logical components and their relationships.

```mermaid
flowchart TB
    subgraph PRESENTATION[Presentation Layer]
        WEB[Web Application]
        ADMIN[Administration UI]
        API_CLIENT[API Client]
    end

    subgraph CONTROL[Control Plane]
        API[API Gateway and FastAPI]
        IAM[Identity and Access Management]
        PROJECT[Project Management]
        AGENT_MGMT[Agent Management]
        TOOL_MGMT[Tool Management]
        WORKFLOW_MGMT[Workflow Management]
        APPROVAL[Approval Management]
        POLICY[Policy Management]
    end

    subgraph CORE[Agent Harness Core]
        REGISTRY[Agent Registry]
        DEFINITION[Agent Definition Service]
        RUNTIME[Agent Runtime]
        ORCHESTRATOR[Execution Orchestrator]
        CONTEXT[Execution Context]
        FRAMEWORK[Framework Adapter]
    end

    subgraph GATEWAYS[Controlled Capability Gateways]
        LLM[LLM Gateway]
        TOOL[Tool Execution Gateway]
    end

    subgraph INTEGRATION[Enterprise Integration Layer]
        HTTP[HTTP Adapter]
        MCP[MCP Adapter]
        DATABASE[Database Adapter]
        GITHUB[GitHub Adapter]
        GITLAB[GitLab Adapter]
        ENTERPRISE[Enterprise Application Adapters]
    end

    subgraph INFRA[Execution Infrastructure]
        WORKERS[Execution Workers]
        QUEUE[Message Broker]
        CACHE[Redis]
        SCHEDULER[Scheduler]
    end

    subgraph DATA[Data and Persistence]
        PG[(PostgreSQL)]
        OBJECT[(Object Storage)]
        EVENTS[(Audit and Event Store)]
    end

    subgraph EXTERNAL[External Systems]
        MODELS[LLM Providers]
        REPOS[GitHub and GitLab]
        BUSINESS[Enterprise Applications]
        DBS[External Databases]
        MCP_SERVERS[MCP Servers]
    end

    WEB --> API_CLIENT
    ADMIN --> API_CLIENT
    API_CLIENT --> API

    API --> IAM
    API --> PROJECT
    API --> AGENT_MGMT
    API --> TOOL_MGMT
    API --> WORKFLOW_MGMT
    API --> APPROVAL

    AGENT_MGMT --> REGISTRY
    REGISTRY --> DEFINITION
    DEFINITION --> RUNTIME
    RUNTIME --> CONTEXT
    RUNTIME --> ORCHESTRATOR
    ORCHESTRATOR --> FRAMEWORK

    FRAMEWORK --> LLM
    FRAMEWORK --> TOOL

    LLM --> MODELS

    TOOL --> POLICY
    TOOL --> HTTP
    TOOL --> MCP
    TOOL --> DATABASE
    TOOL --> GITHUB
    TOOL --> GITLAB
    TOOL --> ENTERPRISE

    HTTP --> BUSINESS
    MCP --> MCP_SERVERS
    DATABASE --> DBS
    GITHUB --> REPOS
    GITLAB --> REPOS
    ENTERPRISE --> BUSINESS

    ORCHESTRATOR --> WORKERS
    WORKERS --> QUEUE
    WORKERS --> CACHE
    SCHEDULER --> QUEUE

    IAM --> PG
    PROJECT --> PG
    AGENT_MGMT --> PG
    TOOL_MGMT --> PG
    APPROVAL --> PG
    WORKERS --> PG
    WORKERS --> OBJECT
    TOOL --> EVENTS
```

The diagram represents logical responsibilities. It does not imply that every box is a separate deployable microservice. The initial implementation can use a modular FastAPI backend and independently deployed workers.

## 5. Component ownership and responsibilities

### 5.1 Presentation Layer

| Component | Responsibility |
|---|---|
| Web Application | User-facing application and project workspace. |
| Administration UI | Platform configuration and governance administration. |
| API Client | HTTP communication, authentication handling, and API response normalization. |

The frontend must not connect directly to PostgreSQL, Redis, RabbitMQ, model providers, or enterprise credentials.

### 5.2 Control Plane

The Control Plane manages platform configuration, identities, governance, and lifecycle operations.

| Module | Main services | Primary responsibility |
|---|---|---|
| Identity and Access Management | Authentication, identity, membership, RBAC | Establish trusted identity and access context. |
| Project Management | Project catalog, project lifecycle | Manage projects and ownership. |
| Agent Management | Agent catalog, definition management, versioning | Register and manage agent definitions. |
| Tool Management | Tool catalog, tool registration | Register available platform tools. |
| Workflow Management | Workflow definitions and lifecycle | Manage multi-step workflow configurations. |
| Approval Management | Approval requests and decisions | Coordinate human approval. |
| Policy Management | Policy evaluation and policy administration | Define and evaluate governance rules. |

Control Plane services should expose application-level interfaces and should not directly implement external provider API calls.

### 5.3 Agent Harness Core

The Agent Harness Core is responsible for executing agent definitions.

| Component | Responsibility |
|---|---|
| Agent Registry | Resolve registered agent definitions and versions. |
| Agent Definition Service | Load, validate, and interpret declarative agent definitions. |
| Agent Runtime | Manage execution lifecycle. |
| Execution Orchestrator | Coordinate execution steps and state transitions. |
| Execution Context | Carry trusted tenant, agent, identity, execution, and correlation context. |
| Framework Adapter | Connect the core to the selected agent execution framework. |

The core must not directly depend on:

- LangGraph-specific APIs.
- Provider-specific LLM SDKs.
- GitHub or GitLab clients.
- Database drivers for external business databases.
- Enterprise application SDKs.

These capabilities are accessed through contracts.

### 5.4 Capability Gateways

Two gateways provide the controlled access boundary for external capabilities.

**LLM Gateway**

Responsible for:

- Model provider selection.
- Model invocation.
- Provider credentials.
- Request and response normalization.
- Token usage and cost measurement.
- Model-specific resilience.
- Model access policies.

**Tool Execution Gateway**

Responsible for:

- Tool definition resolution.
- Input schema validation.
- Authorization.
- Approval checks.
- Adapter resolution.
- Execution timeout and output limits.
- Output schema validation.
- Execution result normalization.
- Tool execution auditing.

The gateways are independent. Authorization to invoke an LLM does not grant authorization to execute a tool.

### 5.5 Enterprise Integration Layer

| Adapter | Responsibility |
|---|---|
| HTTP Adapter | Controlled REST API invocation. |
| MCP Adapter | Communication with approved MCP servers. |
| Database Adapter | Controlled database operations. |
| GitHub Adapter | GitHub repository operations. |
| GitLab Adapter | GitLab repository operations. |
| Enterprise Application Adapters | Integrate with systems such as Jira, ServiceNow, Salesforce, and internal business services. |

Each adapter implements a defined interface and uses trusted configuration and platform-managed credentials.

### 5.6 Execution Infrastructure

| Component | Responsibility |
|---|---|
| Execution Workers | Execute long-running agent tasks. |
| Message Broker | Distribute execution commands and events. |
| Redis | Cache, short-lived coordination, and execution-related transient state. |
| Scheduler | Trigger scheduled or delayed executions. |

The message broker is not the authoritative source of execution state. Durable execution state belongs in PostgreSQL or another designated durable state store.

### 5.7 Data and Persistence

| Component | Responsibility |
|---|---|
| PostgreSQL | Authoritative platform relational data. |
| Object Storage | Artifacts, documents, files, and large execution outputs. |
| Audit and Event Store | Durable security and governance records. |

Sensitive data must be protected through tenant isolation, encryption, retention controls, and access policies.

## 6. Module dependency architecture

The backend follows a layered dependency model.

```mermaid
flowchart TB
    API[API Layer]
    APP[Application Layer]
    DOMAIN[Domain Layer]
    PORTS[Domain and Application Contracts]
    INFRA[Infrastructure Implementations]
    EXTERNAL[External Systems]

    API --> APP
    APP --> DOMAIN
    APP --> PORTS
    INFRA --> PORTS
    INFRA --> EXTERNAL

    DOMAIN -. No infrastructure dependency .-> INFRA
```

### Dependency rules

1. API endpoints call application services.
2. Application services coordinate domain objects and infrastructure through contracts.
3. Domain modules contain business rules and domain models.
4. Infrastructure modules implement repository, messaging, storage, provider, and external-system contracts.
5. Infrastructure implementations are injected into application services.
6. Domain modules must not import infrastructure implementations.
7. Framework-specific implementations must remain behind framework adapter contracts.

These rules must be enforced through code review and automated dependency checks.

## 7. Core interfaces and contracts

Interfaces define how modules communicate without coupling to implementation details.

### 7.1 Agent execution contracts

```python
from typing import Protocol, Any


class AgentExecutor(Protocol):
    async def execute(
        self,
        context: "AgentExecutionContext",
    ) -> "AgentExecutionResult":
        ...


class AgentFrameworkAdapter(Protocol):
    async def execute(
        self,
        definition: "AgentDefinition",
        context: "AgentExecutionContext",
    ) -> "AgentExecutionResult":
        ...
```

The application orchestrator uses `AgentExecutor`. A concrete framework adapter implements framework-specific execution.

### 7.2 LLM Gateway contract

```python
from typing import Protocol, Any


class LLMGateway(Protocol):
    async def invoke(
        self,
        request: "LLMRequest",
    ) -> "LLMResponse":
        ...
```

The runtime depends on this contract, not on OpenAI, Azure OpenAI, Anthropic, or another provider SDK.

### 7.3 Tool Gateway contract

```python
from typing import Protocol


class ToolExecutionGateway(Protocol):
    async def execute(
        self,
        identity: "ToolIdentity",
        invocation: "ToolInvocation",
    ) -> "ToolExecutionResult":
        ...
```

The gateway is the mandatory execution boundary for all agent tool calls.

### 7.4 Tool adapter contract

```python
from typing import Protocol, Any


class ToolAdapter(Protocol):
    tool_type: str

    async def execute(
        self,
        invocation: "ToolInvocation",
    ) -> dict[str, Any]:
        ...

    async def health_check(self) -> bool:
        ...
```

The adapter registry resolves implementations using the tool ID and tool type.

### 7.5 Repository contract

```python
from typing import Protocol, Any


class Repository(Protocol):
    async def get(
        self,
        identifier: str,
    ) -> Any:
        ...

    async def save(
        self,
        entity: Any,
    ) -> None:
        ...
```

Each domain can define a more specific repository interface. This generic contract is illustrative and should not replace domain-specific repository methods.

### 7.6 Messaging contract

```python
from typing import Protocol, Any


class MessagePublisher(Protocol):
    async def publish(
        self,
        topic: str,
        payload: dict[str, Any],
    ) -> None:
        ...
```

Application services publish messages through this interface. RabbitMQ is an infrastructure implementation, not an application dependency.

## 8. Detailed wiring — Agent execution

This sequence shows how an agent execution moves through the platform.

```mermaid
sequenceDiagram
    actor User
    participant API as FastAPI
    participant IAM as Identity Service
    participant APP as Execution Application Service
    participant REG as Agent Registry
    participant DB as PostgreSQL
    participant MQ as Message Broker
    participant Worker as Execution Worker
    participant Runtime as Agent Runtime
    participant LLM as LLM Gateway
    participant Tool as Tool Execution Gateway
    participant Audit as Audit Service

    User->>API: Request agent execution
    API->>IAM: Validate identity
    IAM-->>API: Trusted Identity Context

    API->>APP: Start execution
    APP->>REG: Resolve agent definition
    REG-->>APP: Agent definition and version

    APP->>DB: Create execution record
    APP->>MQ: Publish execution command
    APP-->>API: Execution accepted
    API-->>User: Execution ID

    MQ->>Worker: Consume command
    Worker->>DB: Load execution context
    Worker->>Runtime: Execute agent

    Runtime->>LLM: Model invocation
    LLM-->>Runtime: Model response

    opt Agent requests a tool
        Runtime->>Tool: Tool invocation
        Tool->>Tool: Validate and authorize
        Tool->>Tool: Resolve and execute adapter
        Tool->>Audit: Record execution event
        Tool-->>Runtime: Tool execution result
    end

    Runtime-->>Worker: Agent execution result
    Worker->>DB: Persist final state
    Worker->>Audit: Record execution completion
```

### Execution ownership

- API accepts the execution request and establishes trusted identity.
- Application service creates the execution record and publishes the command.
- Worker owns the active execution lifecycle.
- Agent Runtime executes the agent.
- Gateways mediate model and tool access.
- Persistence services record execution state and results.
- Audit services capture security-relevant events.

The API request should not remain open while a long-running agent executes.

## 9. Detailed wiring — Tool execution

```mermaid
sequenceDiagram
    participant Runtime as Agent Runtime
    participant Gateway as Tool Execution Gateway
    participant Registry as Tool Registry
    participant Auth as Authorization Service
    participant Approval as Approval Service
    participant AdapterRegistry as Adapter Registry
    participant Adapter as Tool Adapter
    participant Secret as Credential Resolver
    participant External as External System
    participant Audit as Audit Service

    Runtime->>Gateway: Execute invocation
    Gateway->>Registry: Resolve tool ID and version
    Registry-->>Gateway: Tool definition

    Gateway->>Gateway: Validate input schema
    Gateway->>Auth: Authorize trusted identity and invocation

    alt Denied
        Auth-->>Gateway: DENY
        Gateway->>Audit: Record rejection
        Gateway-->>Runtime: REJECTED
    else Approval required
        Auth-->>Gateway: REQUIRE_APPROVAL
        Gateway->>Approval: Create or resolve approval
        Gateway->>Audit: Record approval requirement
        Gateway-->>Runtime: APPROVAL_REQUIRED
    else Allowed
        Auth-->>Gateway: ALLOW
        Gateway->>AdapterRegistry: Resolve adapter
        AdapterRegistry-->>Gateway: Adapter
        Gateway->>Adapter: Execute invocation
        Adapter->>Secret: Resolve credentials
        Secret-->>Adapter: Credential
        Adapter->>External: Execute provider operation
        External-->>Adapter: Response
        Adapter-->>Gateway: Normalized result
        Gateway->>Gateway: Validate output schema
        Gateway->>Audit: Record execution
        Gateway-->>Runtime: SUCCEEDED
    end
```

### Critical security invariant

No adapter is allowed to execute until authorization has returned an explicit ALLOW decision for the exact invocation.

An approval-required result is not equivalent to authorization. Execution must resume only after the approval workflow produces a verifiable authorization decision.

## 10. Service wiring and dependency injection

The composition root is responsible for constructing infrastructure implementations and injecting them into application services.

Example logical dependency graph:

```mermaid
flowchart TB
    MAIN[Application Composition Root]

    MAIN --> SETTINGS[Configuration]
    MAIN --> DB[Database Engine]
    MAIN --> MQ[Message Broker]
    MAIN --> CACHE[Redis]
    MAIN --> STORAGE[Object Storage]

    MAIN --> REPOSITORIES[Repository Implementations]
    MAIN --> SERVICES[Application Services]
    MAIN --> GATEWAYS[Gateway Services]
    MAIN --> ADAPTERS[Adapter Implementations]

    DB --> REPOSITORIES
    REPOSITORIES --> SERVICES

    SETTINGS --> GATEWAYS
    SERVICES --> GATEWAYS

    SETTINGS --> ADAPTERS
    GATEWAYS --> ADAPTERS
    ADAPTERS --> STORAGE
```

### Composition root responsibilities

- Load and validate application settings.
- Initialize database and messaging clients.
- Initialize infrastructure adapters.
- Register domain repositories.
- Register application services.
- Register LLM providers and tool adapters.
- Configure authentication and authorization services.
- Wire API dependencies.
- Manage startup and shutdown lifecycle.

Business logic must not construct its own infrastructure clients.

### Dependency injection example

```python
class ApplicationContainer:
    def __init__(
        self,
        *,
        agent_registry,
        tool_registry,
        authorization_service,
        adapter_registry,
        llm_gateway,
        execution_repository,
        message_publisher,
    ) -> None:
        self.agent_registry = agent_registry
        self.tool_registry = tool_registry
        self.authorization_service = authorization_service
        self.adapter_registry = adapter_registry
        self.llm_gateway = llm_gateway
        self.execution_repository = execution_repository
        self.message_publisher = message_publisher
```

This is a conceptual example. The actual container should use typed constructors and explicit provider lifecycle management.

## 11. Suggested backend module organization

```text
backend/src/foundry/
├── api/
│   └── v1/
│       ├── router.py
│       ├── endpoints/
│       └── dependencies.py
│
├── application/
│   ├── services/
│   ├── commands/
│   ├── queries/
│   └── contracts/
│
├── domains/
│   ├── identity/
│   ├── projects/
│   ├── agents/
│   ├── executions/
│   ├── tools/
│   ├── workflows/
│   ├── approvals/
│   ├── policies/
│   ├── audit/
│   └── usage/
│
├── infrastructure/
│   ├── database/
│   ├── messaging/
│   ├── cache/
│   ├── storage/
│   ├── security/
│   ├── llm/
│   ├── agent_frameworks/
│   └── external/
│
├── workers/
│   ├── execution/
│   ├── scheduled/
│   └── consumers/
│
├── bootstrap/
│   ├── container.py
│   ├── providers.py
│   └── lifecycle.py
│
└── main.py
```

**Repository alignment:** existing implementation paths and package names should be migrated deliberately rather than renamed implicitly. If the current repository still uses `agent_harness`, maintain that package name until a controlled repository-wide rename is approved.

## 12. Communication patterns

| Interaction | Pattern | Reason |
|---|---|---|
| Frontend to backend | REST API | Simple request-response interaction. |
| API to application services | In-process calls | Low latency and clear application boundaries. |
| Application service to repository | Contract-based calls | Persistence independence. |
| API to execution worker | Asynchronous message | Long-running execution. |
| Worker to LLM Gateway | In-process service contract initially | Centralized model governance. |
| Runtime to Tool Gateway | In-process service contract initially | Centralized tool governance. |
| Adapter to external provider | HTTPS API | External integration. |
| Services to audit | Application contract and durable event publication | Consistent audit trail. |
| Workers to shared execution state | PostgreSQL | Durable execution state. |

Do not introduce network-based microservice calls between modules merely to create deployment separation. Start with explicit modular boundaries and extract services when there is a measurable operational or scaling reason.

## 13. Cross-cutting components

The following capabilities are shared across multiple modules.

| Capability | Main consumers |
|---|---|
| Authentication | API, Control Plane, workers |
| Authorization | API, tool gateway, approval service |
| Tenant context | All application and persistence boundaries |
| Secrets management | LLM Gateway, integration adapters |
| Audit logging | IAM, tools, approvals, executions |
| OpenTelemetry | API, workers, gateways, adapters |
| Rate limiting | API, LLM Gateway, Tool Gateway |
| Usage metering | LLM Gateway, execution services |
| Configuration | All deployable components |
| Error normalization | API, gateways, adapters |

Cross-cutting services must be exposed through explicit contracts where appropriate, rather than creating hidden global dependencies.

## 14. Security boundaries and trust zones

```mermaid
flowchart TB
    subgraph UNTRUSTED[Untrusted Zone]
        USER[User Input]
        AGENT_OUTPUT[Agent Output]
        EXT_CONTENT[External Content]
    end

    subgraph PLATFORM[Trusted Platform Zone]
        API[API and Identity]
        POLICY[Policy Enforcement]
        RUNTIME[Agent Runtime]
        LLM[LLM Gateway]
        TOOL[Tool Execution Gateway]
        APPROVAL[Human Approval]
        AUDIT[Audit]
    end

    subgraph CREDENTIALS[Credential Boundary]
        SECRETS[Secrets Manager]
    end

    subgraph ENTERPRISE[Enterprise Trust Boundary]
        REPOS[Source Control]
        APPS[Business Applications]
        DB[Business Databases]
        MODELS[Model Providers]
    end

    USER --> API
    API --> POLICY
    POLICY --> RUNTIME
    RUNTIME --> LLM
    RUNTIME --> TOOL
    TOOL --> APPROVAL
    TOOL --> SECRETS
    LLM --> SECRETS

    TOOL --> REPOS
    TOOL --> APPS
    TOOL --> DB
    LLM --> MODELS

    EXT_CONTENT --> RUNTIME
    RUNTIME --> AUDIT
    TOOL --> AUDIT
```

### Security rules

1. External content is untrusted, even when retrieved from an approved system.
2. Agent definitions cannot grant themselves permissions.
3. Credentials are never passed to the agent runtime.
4. Tenant context is derived from trusted platform identity.
5. Tool access is authorized per resource and operation.
6. High-risk actions require human approval.
7. Policy or authorization outages fail closed for protected operations.
8. Audit events must not contain raw credentials or unnecessary sensitive payloads.
9. The agent cannot bypass the Tool Execution Gateway.
10. Model responses and tool responses must be treated as potentially untrusted data.

## 15. Deployment topology

The logical component model can initially be deployed using a small number of runtime units.

```mermaid
flowchart TB
    USER[Browser]
    LB[Ingress / Reverse Proxy]

    subgraph APP[Application Runtime]
        API[FastAPI Application]
    end

    subgraph EXEC[Execution Runtime]
        WORKER[Agent Execution Workers]
        SCHED[Scheduler]
    end

    subgraph INFRA[Infrastructure]
        PG[(PostgreSQL)]
        REDIS[(Redis)]
        MQ[(RabbitMQ)]
        OBJ[(S3-Compatible Storage)]
    end

    USER --> LB
    LB --> API

    API --> PG
    API --> REDIS
    API --> MQ

    MQ --> WORKER
    SCHED --> MQ

    WORKER --> PG
    WORKER --> REDIS
    WORKER --> OBJ
```

External provider APIs are reached from the application and worker runtimes through approved outbound network paths.

The frontend is a separately built static application and does not need privileged network access to infrastructure services.

## 16. Architecture decisions

| ID | Decision |
|---|---|
| CAD-001 | Use a modular monolith for the initial backend implementation. |
| CAD-002 | Separate API, application, domain, and infrastructure layers. |
| CAD-003 | Use contracts to isolate domain and application logic from infrastructure implementations. |
| CAD-004 | Keep the Agent Harness Core independent of agent frameworks. |
| CAD-005 | Centralize all model access through the LLM Gateway. |
| CAD-006 | Centralize all tool access through the Tool Execution Gateway. |
| CAD-007 | Use adapters for provider and enterprise-system integrations. |
| CAD-008 | Use asynchronous workers for long-running agent executions. |
| CAD-009 | Use PostgreSQL for authoritative platform state. |
| CAD-010 | Use explicit tenant-aware authorization at service and persistence boundaries. |
| CAD-011 | Keep human approval separate from ordinary authorization. |
| CAD-012 | Use a composition root for dependency injection and lifecycle management. |
| CAD-013 | Keep infrastructure implementations replaceable. |
| CAD-014 | Treat audit and observability as cross-cutting platform capabilities. |

## 17. Implementation and validation checklist

- [ ] Every domain has a defined ownership boundary.
- [ ] Application services depend on interfaces rather than concrete infrastructure.
- [ ] Agent framework implementations are isolated behind framework contracts.
- [ ] LLM provider access is centralized.
- [ ] Tool provider access is centralized.
- [ ] Tool adapters cannot bypass authorization.
- [ ] Trusted tenant context is propagated across asynchronous execution.
- [ ] Execution state is durable.
- [ ] Messaging is used for asynchronous work.
- [ ] Dependency injection is managed by the composition root.
- [ ] Audit events are generated for security-relevant actions.
- [ ] Secrets are isolated from agent inputs and outputs.
- [ ] Unit and integration tests verify component boundaries.
- [ ] Dependency rules are enforced automatically.

## 18. Recommended next architecture artifacts

The component architecture should be complemented by:

1. **Container Diagram:** deployment units, runtime boundaries, and infrastructure dependencies.
2. **Sequence Diagrams:** detailed execution, approval, tool invocation, and failure workflows.
3. **Deployment Diagram:** infrastructure topology and network boundaries.
4. **Interface Catalog:** complete contracts, schemas, methods, and ownership.
5. **Data Flow Diagram:** sensitive information flows, trust boundaries, and data classification.
6. **Architecture Decision Records:** formal decisions, alternatives, and consequences.

---

**Architecture conclusion**

Foundry should initially be implemented as a modular platform with explicit domain boundaries, contract-driven integration, and asynchronous execution infrastructure.

The most important architectural separation is between:

- Agent execution and agent framework implementation.
- Model invocation and model provider implementation.
- Tool authorization and tool adapter implementation.
- Business logic and infrastructure implementation.
- Platform control and enterprise-system integration.

These boundaries allow Foundry to evolve without making the core platform dependent on any single AI framework, provider, or enterprise technology.
