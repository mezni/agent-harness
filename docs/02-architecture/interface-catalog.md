# Foundry — Interface Catalog

**Document type:** Software Architecture — Interface Catalog  
**Architecture level:** Application, Domain, and Integration  
**Status:** Architecture baseline  
**Scope:** Backend modules, gateways, workers, infrastructure, and external integrations  
**Related document:** Component Architecture and Module Wiring

---

# 1. Purpose

The Interface Catalog defines the communication contracts between Foundry components.

It provides:

- Interface ownership and responsibilities.
- Contract definitions and method signatures.
- Request and response models.
- Communication patterns.
- Error-handling expectations.
- Security and tenant-context requirements.
- Versioning and compatibility rules.

The catalog is the reference for implementing modules independently without introducing unintended dependencies.

# 2. Interface design principles

All interfaces must follow these principles:

| Principle | Requirement |
|---|---|
| Explicit contracts | Every module interaction must have a defined interface. |
| Dependency inversion | Consumers depend on abstractions, not concrete implementations. |
| Typed contracts | Inputs and outputs must have explicit types and validation. |
| Tenant awareness | Tenant context must be explicit where data or permissions are tenant-scoped. |
| Security by default | Authorization must be enforced at the appropriate boundary. |
| Idempotency | Retryable operations must define idempotency behavior. |
| Observability | Requests must support correlation and tracing. |
| Versioning | Breaking contract changes require a versioning strategy. |
| Error normalization | Infrastructure errors must not leak through application boundaries. |
| Framework independence | Domain contracts must not expose framework-specific types. |

# 3. Interface classification

Interfaces are grouped into six categories.

| Category | Purpose | Examples |
|---|---|---|
| Domain interfaces | Define domain-level behavior | AgentRegistry, ToolRegistry |
| Application interfaces | Coordinate use cases | ExecutionService |
| Infrastructure interfaces | Abstract technical capabilities | MessagePublisher, ObjectStorage |
| Gateway interfaces | Control access to external capabilities | LLMGateway, ToolExecutionGateway |
| Integration interfaces | Define provider interactions | GitHubClient, MCPClient |
| API interfaces | Expose platform capabilities externally | REST endpoints |

# 4. Interface ownership matrix

| Interface | Owner | Consumers | Implementation |
|---|---|---|---|
| IdentityProvider | Identity | API, application services | OIDC infrastructure |
| AuthorizationService | Security/Policy | Application services, gateways | Policy engine |
| ProjectRepository | Projects | Project application services | SQLAlchemy |
| AgentRegistry | Agents | Agent Runtime | Registry implementation |
| AgentDefinitionRepository | Agents | Agent Management | PostgreSQL |
| AgentExecutor | Executions | Execution Orchestrator | Core executor |
| AgentFrameworkAdapter | Agent Core | AgentExecutor | LangGraph adapter initially |
| ExecutionRepository | Executions | API, workers | PostgreSQL |
| ExecutionQueue | Executions | Application services, workers | RabbitMQ |
| LLMGateway | Model Access | Agent Runtime | LLM Gateway |
| LLMProvider | Model Access | LLM Gateway | Provider adapters |
| ToolRegistry | Tools | Tool Execution Gateway | Registry implementation |
| ToolAuthorizationService | Security/Policy | Tool Execution Gateway | Authorization service |
| ToolAdapterRegistry | Tools | Tool Execution Gateway | Adapter registry |
| ToolAdapter | Integrations | Tool Execution Gateway | Provider adapters |
| ApprovalService | Governance | Tool Gateway, workflows | Approval service |
| AuditService | Audit | All security-sensitive modules | Audit infrastructure |
| MessagePublisher | Infrastructure | Application services | RabbitMQ |
| ObjectStorage | Infrastructure | Workers, documents | S3-compatible storage |
| CacheService | Infrastructure | Application services | Redis |

# 5. Shared contract models

All application and domain interfaces should use shared, explicitly typed models.

## 5.1 Identity context

**Owner:** Identity and Access Management.

```python
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class IdentityContext:
    subject_id: str
    tenant_id: UUID
    identity_type: str
    roles: frozenset[str]
    scopes: frozenset[str]
    correlation_id: str
```

Requirements:

- Created from a validated authentication context.
- Immutable after creation.
- Tenant ID must originate from trusted identity or membership resolution.
- Agent-supplied identity information must never override it.
- Workers must receive a trusted, validated execution context rather than an arbitrary identity payload.

## 5.2 Execution context

**Owner:** Agent Execution Domain.

```python
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Any


@dataclass(frozen=True)
class AgentExecutionContext:
    execution_id: UUID
    tenant_id: UUID
    agent_id: str
    agent_version: str
    identity: IdentityContext
    input_data: dict[str, Any]
    correlation_id: str
    created_at: datetime
```

Requirements:

- Immutable execution identity.
- Explicit tenant and agent identity.
- Correlation ID propagated across services.
- Input data validated against the agent definition.
- No raw credentials or internal authorization secrets.

## 5.3 Error contract

Application services should expose normalized errors.

```python
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ApplicationError:
    code: str
    message: str
    retryable: bool
    details: dict[str, Any] | None = None
    correlation_id: str | None = None
```

Error messages must not expose tokens, SQL statements containing sensitive data, internal stack traces, or provider credentials.

# 6. Identity and security interfaces

## 6.1 IdentityProvider

**Owner:** Identity module.

```python
from typing import Protocol


class IdentityProvider(Protocol):
    async def authenticate(
        self,
        credentials: "AuthenticationCredentials",
    ) -> IdentityContext:
        ...
```

Responsibilities:

- Validate user or service credentials.
- Resolve trusted identity.
- Resolve tenant membership.
- Return normalized identity context.

The interface must not accept an agent-generated tenant identifier as authoritative.

## 6.2 AuthorizationService

**Owner:** Security and Policy module.

```python
from typing import Protocol


class AuthorizationService(Protocol):
    async def authorize(
        self,
        identity: IdentityContext,
        action: str,
        resource: str,
        context: dict[str, object] | None = None,
    ) -> "AuthorizationDecision":
        ...
```

Example decision:

```python
from dataclasses import dataclass
from enum import StrEnum


class AuthorizationEffect(StrEnum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    REQUIRE_APPROVAL = "REQUIRE_APPROVAL"


@dataclass(frozen=True)
class AuthorizationDecision:
    effect: AuthorizationEffect
    policy_id: str | None
    reason_code: str
    reason: str
```

Rules:

- Default deny.
- Authorization must be evaluated against trusted identity and canonical resource identifiers.
- Policy failures must fail closed.
- Approval requirements must be distinguishable from ordinary denial.
- An ALLOW decision must not be reused for a different resource or operation.

# 7. Project Management interfaces

## 7.1 ProjectRepository

**Owner:** Projects Domain.

```python
from typing import Protocol
from uuid import UUID


class ProjectRepository(Protocol):
    async def get_by_id(
        self,
        project_id: UUID,
        tenant_id: UUID,
    ) -> "Project | None":
        ...

    async def list_by_tenant(
        self,
        tenant_id: UUID,
        *,
        limit: int,
        offset: int,
    ) -> list["Project"]:
        ...

    async def add(
        self,
        project: "Project",
    ) -> None:
        ...

    async def update(
        self,
        project: "Project",
    ) -> None:
        ...

    async def delete(
        self,
        project_id: UUID,
        tenant_id: UUID,
    ) -> None:
        ...
```

## 7.2 ProjectApplicationService

**Owner:** Project Application Layer.

```python
class ProjectApplicationService(Protocol):
    async def create_project(
        self,
        identity: IdentityContext,
        request: "CreateProjectRequest",
    ) -> "ProjectResponse":
        ...

    async def get_project(
        self,
        identity: IdentityContext,
        project_id: UUID,
    ) -> "ProjectResponse":
        ...

    async def list_projects(
        self,
        identity: IdentityContext,
        request: "ListProjectsRequest",
    ) -> "ProjectListResponse":
        ...
```

The application service owns validation, authorization, and transaction coordination. The repository owns persistence.

# 8. Agent Management interfaces

## 8.1 AgentRegistry

**Owner:** Agent Domain.

```python
from typing import Protocol


class AgentRegistry(Protocol):
    async def register(
        self,
        definition: "AgentDefinition",
    ) -> None:
        ...

    async def get(
        self,
        agent_id: str,
        version: str,
    ) -> "AgentDefinition":
        ...

    async def list_active(
        self,
        tenant_id: UUID,
    ) -> list["AgentDefinition"]:
        ...
```

The registry resolves approved agent definitions. It must not grant permissions merely because a definition declares a tool or capability.

## 8.2 AgentDefinitionRepository

**Owner:** Agent Domain.

```python
class AgentDefinitionRepository(Protocol):
    async def save(
        self,
        definition: "AgentDefinition",
    ) -> None:
        ...

    async def get(
        self,
        agent_id: str,
        version: str,
        tenant_id: UUID,
    ) -> "AgentDefinition | None":
        ...

    async def list_versions(
        self,
        agent_id: str,
        tenant_id: UUID,
    ) -> list[str]:
        ...
```

Definition versions must be immutable after publication. Updates create new versions.

# 9. Agent Execution interfaces

## 9.1 AgentExecutor

**Owner:** Agent Core.

```python
from typing import Protocol


class AgentExecutor(Protocol):
    async def execute(
        self,
        context: AgentExecutionContext,
    ) -> "AgentExecutionResult":
        ...
```

This is the framework-independent execution interface.

## 9.2 AgentFrameworkAdapter

**Owner:** Agent Core.

```python
class AgentFrameworkAdapter(Protocol):
    async def execute(
        self,
        definition: "AgentDefinition",
        context: AgentExecutionContext,
    ) -> "AgentExecutionResult":
        ...

    async def health_check(self) -> bool:
        ...
```

Implementations:

- LangGraph adapter.
- Future Microsoft Agent Framework adapter.
- Other approved framework adapters.

Framework-specific state, message objects, and execution primitives must not leak into the domain contract.

## 9.3 ExecutionRepository

**Owner:** Execution Domain.

```python
class ExecutionRepository(Protocol):
    async def create(
        self,
        execution: "AgentExecution",
    ) -> None:
        ...

    async def get_by_id(
        self,
        execution_id: UUID,
        tenant_id: UUID,
    ) -> "AgentExecution | None":
        ...

    async def update_status(
        self,
        execution_id: UUID,
        tenant_id: UUID,
        status: str,
    ) -> None:
        ...

    async def save_result(
        self,
        execution_id: UUID,
        tenant_id: UUID,
        result: "AgentExecutionResult",
    ) -> None:
        ...
```

Execution state transitions must be validated by the execution domain, not implemented as unrestricted database updates.

## 9.4 ExecutionQueue

**Owner:** Execution Infrastructure.

```python
class ExecutionQueue(Protocol):
    async def publish(
        self,
        command: "ExecutionCommand",
    ) -> None:
        ...

    async def acknowledge(
        self,
        delivery_id: str,
    ) -> None:
        ...

    async def reject(
        self,
        delivery_id: str,
        *,
        requeue: bool,
    ) -> None:
        ...
```

Messaging requirements:

- At-least-once delivery is assumed.
- Consumers must be idempotent.
- Message acknowledgement occurs after the durable processing outcome.
- Failed messages require retry and dead-letter policies.
- Messages must not contain raw credentials.

# 10. LLM Gateway interfaces

## 10.1 LLMGateway

**Owner:** LLM Gateway.

```python
class LLMGateway(Protocol):
    async def invoke(
        self,
        request: "LLMRequest",
    ) -> "LLMResponse":
        ...

    async def stream(
        self,
        request: "LLMRequest",
    ):
        ...
```

## 10.2 LLMProvider

**Owner:** LLM Infrastructure.

```python
class LLMProvider(Protocol):
    provider_id: str

    async def invoke(
        self,
        request: "ProviderLLMRequest",
    ) -> "ProviderLLMResponse":
        ...

    async def health_check(self) -> bool:
        ...
```

## 10.3 LLMRequest

```python
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class LLMRequest:
    execution_id: str
    tenant_id: str
    model_alias: str
    messages: tuple[dict[str, Any], ...]
    temperature: float | None = None
    max_output_tokens: int | None = None
    correlation_id: str | None = None
```

## 10.4 LLMResponse

```python
@dataclass(frozen=True)
class LLMResponse:
    provider_id: str
    model_id: str
    content: str
    input_tokens: int
    output_tokens: int
    finish_reason: str | None
    request_id: str | None
```

The gateway owns:

- Model alias resolution.
- Provider selection.
- Credential resolution.
- Provider request translation.
- Usage metering.
- Timeout and retry policy.
- Provider error normalization.

The interface must not expose provider credentials or hidden internal reasoning.

# 11. Tool Execution interfaces

## 11.1 ToolRegistry

**Owner:** Tools Domain.

```python
class ToolRegistry(Protocol):
    async def register(
        self,
        definition: "ToolDefinition",
    ) -> None:
        ...

    async def get(
        self,
        tool_id: str,
        version: str,
    ) -> "ToolDefinition":
        ...

    async def list_active(
        self,
    ) -> list["ToolDefinition"]:
        ...
```

Tool definitions are platform-managed configuration. Agent declarations cannot activate tools or grant permissions.

## 11.2 ToolAuthorizationService

**Owner:** Security and Policy module.

```python
class ToolAuthorizationService(Protocol):
    async def authorize(
        self,
        identity: "ToolIdentity",
        invocation: "ToolInvocation",
        definition: "ToolDefinition",
    ) -> "ToolAuthorizationDecision":
        ...
```

Authorization must consider:

- Tenant.
- Subject identity.
- Agent identity.
- Tool ID and version.
- Exact operation.
- Canonical resource.
- Resource scope.
- Risk level.
- Approval requirements.

## 11.3 ToolAdapterRegistry

**Owner:** Tools Domain.

```python
class ToolAdapterRegistry(Protocol):
    def register(
        self,
        tool_id: str,
        tool_type: str,
        adapter: "ToolAdapter",
    ) -> None:
        ...

    def get(
        self,
        tool_id: str,
        tool_type: str,
    ) -> "ToolAdapter":
        ...
```

Adapters must be registered through trusted application configuration.

## 11.4 ToolAdapter

```python
class ToolAdapter(Protocol):
    tool_type: str

    async def execute(
        self,
        invocation: "ToolInvocation",
    ) -> dict[str, object]:
        ...

    async def health_check(self) -> bool:
        ...
```

## 11.5 ToolExecutionGateway

```python
class ToolExecutionGateway(Protocol):
    async def execute(
        self,
        identity: "ToolIdentity",
        invocation: "ToolInvocation",
    ) -> "ToolExecutionResult":
        ...
```

The gateway is the mandatory control boundary. It performs definition resolution, input validation, authorization, approval handling, adapter resolution, execution, output validation, and audit recording.

# 12. Enterprise Integration interfaces

## 12.1 CredentialResolver

**Owner:** Security and Integration Infrastructure.

```python
class CredentialResolver(Protocol):
    async def resolve(
        self,
        *,
        tenant_id: UUID,
        credential_reference: str,
    ) -> "ResolvedCredential":
        ...
```

Credential requirements:

- Reference-based access.
- Tenant-aware resolution.
- No credential persistence in tool definitions.
- No raw credentials in logs.
- Rotation and revocation support.
- Explicit credential lifecycle.

## 12.2 HTTPClient

```python
class ExternalHTTPClient(Protocol):
    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json: dict | None = None,
    ) -> dict | list:
        ...
```

The implementation must enforce destination allowlists, timeouts, response-size limits, TLS validation, and redirect restrictions.

## 12.3 MCPClient

```python
class MCPClient(Protocol):
    async def list_tools(
        self,
    ) -> list["MCPToolDefinition"]:
        ...

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict,
    ) -> "MCPToolResult":
        ...
```

The server identity, URL, and approved tool mapping must come from trusted configuration.

## 12.4 RepositoryProviderClient

```python
class RepositoryProviderClient(Protocol):
    async def get_repository(
        self,
        repository: str,
    ) -> dict:
        ...

    async def list_branches(
        self,
        repository: str,
    ) -> list[dict]:
        ...

    async def read_file(
        self,
        repository: str,
        path: str,
        reference: str,
    ) -> dict:
        ...

    async def create_pull_request(
        self,
        repository: str,
        request: dict,
    ) -> dict:
        ...
```

GitHub and GitLab implementations may have different native APIs but must expose normalized application results where the behavior is equivalent.

Provider-specific capabilities must remain explicit when there is no safe common abstraction.

# 13. Approval interfaces

## 13.1 ApprovalService

**Owner:** Governance Domain.

```python
class ApprovalService(Protocol):
    async def request_approval(
        self,
        request: "ApprovalRequest",
    ) -> "ApprovalRecord":
        ...

    async def get_approval(
        self,
        approval_id: UUID,
        tenant_id: UUID,
    ) -> "ApprovalRecord":
        ...

    async def record_decision(
        self,
        approval_id: UUID,
        identity: IdentityContext,
        decision: "ApprovalDecision",
    ) -> "ApprovalRecord":
        ...

    async def verify_approval(
        self,
        approval_reference: UUID,
        invocation: "ToolInvocation",
    ) -> bool:
        ...
```

Approval must be bound to the exact action, resource, tenant, and relevant invocation context. An approval for one repository operation must not authorize a different operation.

Approval records must include:

- Requester.
- Approver.
- Tenant.
- Action.
- Resource.
- Decision.
- Timestamp.
- Expiration.
- Reason.
- Policy reference.

# 14. Audit and observability interfaces

## 14.1 AuditService

```python
class AuditService(Protocol):
    async def record(
        self,
        event: "AuditEvent",
    ) -> None:
        ...
```

Audit event:

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    tenant_id: str
    actor_id: str
    action: str
    resource: str
    outcome: str
    timestamp: datetime
    correlation_id: str
    metadata: dict
```

Audit requirements:

- Append-only behavior.
- Tenant-aware access.
- Integrity protection.
- Retention policy.
- No secrets.
- No unnecessary sensitive payloads.
- Recording of denied and approval-required actions, not only successful actions.

## 14.2 TelemetryService

```python
class TelemetryService(Protocol):
    def record_event(
        self,
        name: str,
        attributes: dict,
    ) -> None:
        ...

    def record_metric(
        self,
        name: str,
        value: float,
        attributes: dict | None = None,
    ) -> None:
        ...
```

Production implementation should use OpenTelemetry APIs and preserve trace context across asynchronous boundaries.

# 15. Infrastructure interfaces

## 15.1 MessagePublisher

```python
class MessagePublisher(Protocol):
    async def publish(
        self,
        topic: str,
        payload: dict,
        *,
        message_id: str,
        correlation_id: str,
    ) -> None:
        ...
```

## 15.2 CacheService

```python
class CacheService(Protocol):
    async def get(
        self,
        key: str,
    ) -> bytes | None:
        ...

    async def set(
        self,
        key: str,
        value: bytes,
        *,
        ttl_seconds: int,
    ) -> None:
        ...

    async def delete(
        self,
        key: str,
    ) -> None:
        ...
```

Cache keys must include tenant scope when caching tenant-specific information. Cache must not be the authoritative store for durable execution state.

## 15.3 ObjectStorage

```python
class ObjectStorage(Protocol):
    async def upload(
        self,
        key: str,
        content: bytes,
        content_type: str,
    ) -> None:
        ...

    async def download(
        self,
        key: str,
    ) -> bytes:
        ...

    async def delete(
        self,
        key: str,
    ) -> None:
        ...
```

Object access must enforce tenant ownership, size limits, content validation, and appropriate retention policies.

# 16. API interface catalog

The following endpoints represent the proposed public backend API surface.

All protected endpoints require authenticated identity and tenant authorization.

| Method | Endpoint | Owner | Purpose |
|---|---|---|---|
| GET | `/api/v1/projects` | Projects | List projects |
| POST | `/api/v1/projects` | Projects | Create project |
| GET | `/api/v1/projects/{project_id}` | Projects | Get project |
| PATCH | `/api/v1/projects/{project_id}` | Projects | Update project |
| GET | `/api/v1/agents` | Agents | List agents |
| POST | `/api/v1/agents` | Agents | Register agent |
| GET | `/api/v1/agents/{agent_id}` | Agents | Get agent |
| POST | `/api/v1/executions` | Executions | Start execution |
| GET | `/api/v1/executions/{execution_id}` | Executions | Get execution |
| GET | `/api/v1/executions/{execution_id}/events` | Executions | Read execution events |
| POST | `/api/v1/executions/{execution_id}/cancel` | Executions | Request cancellation |
| GET | `/api/v1/tools` | Tools | List available tools |
| GET | `/api/v1/approvals` | Approvals | List approval requests |
| POST | `/api/v1/approvals/{approval_id}/decision` | Approvals | Submit decision |
| GET | `/api/v1/audit-events` | Audit | Query authorized audit events |

API design requirements:

- Use Pydantic request and response models.
- Use consistent pagination.
- Use explicit HTTP status codes.
- Return normalized error responses.
- Enforce tenant and resource authorization.
- Never expose internal credentials or provider configuration.
- Use idempotency keys for execution creation where appropriate.
- Use asynchronous execution for long-running operations.

# 17. Communication and delivery semantics

| Interface | Communication | Delivery guarantee |
|---|---|---|
| API → Application Service | In-process async | Request-response |
| Application → Repository | In-process async | Transaction-bound |
| Application → Execution Queue | Asynchronous | At-least-once |
| Worker → Agent Runtime | In-process async | Execution-scoped |
| Agent Runtime → LLM Gateway | In-process async initially | Request-response or streaming |
| Agent Runtime → Tool Gateway | In-process async initially | Request-response |
| Tool Adapter → Provider | HTTPS | Provider-dependent |
| Service → Audit | Durable event or transaction-aware persistence | Must not silently lose required audit events |

For operations requiring atomic database state changes and message publication, use the transactional outbox pattern.

For tool operations, distinguish:

- Request accepted.
- Operation started.
- Provider operation completed.
- Result persisted.
- Audit event persisted.

A timeout does not necessarily mean an external operation failed. The provider may have completed it without the client receiving the response.

# 18. Contract versioning

## 18.1 Internal contracts

Internal Python interfaces should evolve using:

- Explicit type definitions.
- Backward-compatible additions.
- Deprecation periods.
- Contract tests.
- Controlled package-level changes.

Breaking internal changes must be coordinated between owners and consumers.

## 18.2 External APIs

REST APIs use versioned paths:

```text
/api/v1/...
/api/v2/...
```

A breaking API change requires a new major API version or an explicitly managed migration.

## 18.3 Tool definitions

Tool definitions use immutable versions.

Example:

```text
github.repository.read@1.0.0
github.file.write@1.0.0
gitlab.merge_request.create@1.0.0
```

Changes to input or output schemas that break existing consumers require a new major version.

## 18.4 Message contracts

Messages must include:

```json
{
  "message_id": "uuid",
  "message_type": "execution.requested",
  "schema_version": "1.0",
  "tenant_id": "uuid",
  "correlation_id": "correlation-id",
  "occurred_at": "2026-12-20T12:00:00Z",
  "payload": {}
}
```

Consumers must validate message schema versions and reject unsupported breaking versions safely.

# 19. Contract testing strategy

Each interface must have tests at three levels.

### Unit contract tests

Validate:

- Required fields.
- Types.
- Return values.
- Error behavior.
- Business invariants.

### Integration contract tests

Validate:

- Concrete implementation compatibility.
- Database behavior.
- Provider response mapping.
- Message serialization.
- Credential resolution.

### Consumer-driven contract tests

Validate that consumers rely only on the documented contract and that provider implementations preserve expected behavior.

Examples:

| Contract | Test |
|---|---|
| AgentExecutor | Runtime returns normalized result |
| LLMGateway | Provider errors are normalized |
| ToolExecutionGateway | Denied requests never reach adapters |
| ApprovalService | Approval cannot be reused for a different invocation |
| ProjectRepository | Tenant isolation |
| ExecutionQueue | Duplicate delivery is handled safely |
| ObjectStorage | Tenant-scoped access |
| AuditService | Required security events are durable |

# 20. Interface implementation priorities

| Priority | Interfaces | Build stage |
|---|---|---|
| P0 | IdentityProvider, AuthorizationService | Security foundations |
| P0 | AgentRegistry, AgentExecutor | Agent Core |
| P0 | ExecutionRepository, ExecutionQueue | Distributed execution |
| P0 | LLMGateway | Model access |
| P0 | ToolRegistry, ToolAuthorizationService | Tool governance |
| P0 | ToolAdapterRegistry, ToolAdapter | Tool integration |
| P1 | ApprovalService | Human governance |
| P1 | AuditService | Security auditability |
| P1 | CredentialResolver | Enterprise credential integration |
| P1 | MessagePublisher | Infrastructure |
| P1 | ObjectStorage | Artifact management |
| P2 | TelemetryService | Advanced observability |
| P2 | Workflow interfaces | Workflow orchestration |
| P2 | Usage and FinOps interfaces | Cost governance |

# 21. Implementation governance

Every new interface must have:

1. A clearly identified owner.
2. A defined consumer.
3. Typed request and response models.
4. Explicit failure semantics.
5. Security and tenant-context requirements.
6. Defined transaction and idempotency behavior where applicable.
7. Unit and integration contract tests.
8. Documentation of breaking changes.

Avoid creating interfaces for every class. Interfaces should represent meaningful boundaries, replaceable implementations, or independently testable contracts.

# 22. Architecture acceptance criteria

- [ ] All major component interactions are represented.
- [ ] Each interface has a clear owner.
- [ ] Each interface has known consumers.
- [ ] Core contracts do not depend on infrastructure SDKs.
- [ ] Framework-specific types do not leak into domain contracts.
- [ ] Tenant context is explicit and trusted.
- [ ] Security-sensitive operations have authorization contracts.
- [ ] Tool access uses the Tool Execution Gateway.
- [ ] Model access uses the LLM Gateway.
- [ ] Approval is bound to the requested action and resource.
- [ ] Async messages have schema versions and correlation identifiers.
- [ ] Retry and idempotency behavior is documented.
- [ ] Contract tests are defined.
- [ ] Breaking changes follow controlled versioning.

---

# 23. Architectural conclusion

The Interface Catalog establishes the contract boundaries that make Foundry modular and extensible.

The most important interfaces are:

- `AgentExecutor` — framework-independent agent execution.
- `LLMGateway` — controlled model access.
- `ToolExecutionGateway` — controlled tool access.
- `AuthorizationService` — centralized access decisions.
- `ApprovalService` — human authorization for sensitive operations.
- `ExecutionRepository` — durable execution state.
- `ExecutionQueue` — asynchronous execution distribution.
- `CredentialResolver` — isolated enterprise credential access.
- `AuditService` — traceable governance and security events.

The implementation should preserve these boundaries even when the platform is deployed as a modular monolith.

**The contract is the architectural boundary; the implementation behind it remains replaceable.**
