# Foundry — Class Diagram and Domain Model Architecture

**Document ID:** ARC-CLS-001  
**Architecture Level:** Domain and Software Architecture  
**Status:** Architecture Baseline  
**Scope:** Core entities, value objects, attributes, operations, inheritance, associations, and multiplicities.

---

## 1. Purpose

This document defines the foundational object model for Foundry.

The class model establishes:

- The principal business entities and their responsibilities.
- Attributes and operations owned by each class.
- Relationships and multiplicities.
- Inheritance and interface implementation.
- Aggregate boundaries and ownership.
- Separation between domain objects, application services, and infrastructure adapters.
- Rules for implementing the model without creating tight coupling between modules.

The model is a logical architecture baseline. It is not intended to represent every database table, API DTO, or implementation class.

## 2. Domain modeling principles

Foundry will follow these principles:

1. **Domain-driven design:** Organize the model around business capabilities and bounded contexts.
2. **Aggregate consistency:** Each aggregate root controls changes to its internal objects.
3. **Explicit identity:** Entities have stable identifiers independent of their attributes.
4. **Value-object semantics:** Immutable objects represent concepts such as versions, execution identity, and resource references.
5. **Dependency inversion:** Domain logic does not depend on infrastructure implementations.
6. **Tenant isolation:** Tenant ownership is explicit for tenant-scoped resources.
7. **Agent autonomy boundaries:** An agent definition may declare capabilities, but cannot grant permissions.
8. **Auditable execution:** Significant state transitions and security decisions generate auditable events.
9. **Version immutability:** Published agent and tool versions are immutable.
10. **Controlled lifecycle:** State transitions are validated through domain operations.

## 3. Bounded contexts and class ownership

| Bounded context | Main classes | Responsibility |
|---|---|---|
| Identity & Access | Tenant, User, Membership, Role | Identity and access management |
| Project Management | Project, ProjectMember | Organize business work |
| Agent Management | Agent, AgentVersion, AgentDefinition | Define and manage agents |
| Execution | Execution, ExecutionStep, ExecutionContext | Run and track agents |
| Tool Management | ToolDefinition, ToolInvocation | Register and invoke capabilities |
| Authorization | Permission, Policy, AuthorizationDecision | Enforce access decisions |
| Governance | ApprovalRequest, ApprovalDecision | Human approval lifecycle |
| Integration | IntegrationConnection, CredentialReference | Connect enterprise systems |
| Model Management | ModelProvider, ModelDeployment | Configure model access |
| Audit | AuditEvent | Record security and business events |
| FinOps | UsageRecord, CostRecord | Track consumption and costs |

## 4. Core domain class diagram

The following diagram illustrates the main domain entities and their relationships.

```mermaid
classDiagram
direction TB

class Tenant {
    +UUID id
    +string name
    +string slug
    +TenantStatus status
    +datetime created_at
    +activate()
    +suspend(reason)
    +update_settings(settings)
}

class User {
    +UUID id
    +string external_subject
    +string email
    +string display_name
    +UserStatus status
    +datetime created_at
    +activate()
    +deactivate()
    +update_profile(profile)
}

class Membership {
    +UUID id
    +UUID tenant_id
    +UUID user_id
    +MembershipStatus status
    +datetime joined_at
    +add_role(role)
    +remove_role(role)
    +suspend()
    +activate()
}

class Role {
    +UUID id
    +string name
    +string description
    +bool is_system
    +add_permission(permission)
    +remove_permission(permission)
}

class Permission {
    +UUID id
    +string resource
    +string action
    +string effect
    +bool enabled
    +matches(resource, action)
}

class Project {
    +UUID id
    +UUID tenant_id
    +string name
    +string description
    +ProjectStatus status
    +datetime created_at
    +rename(name)
    +update_description(description)
    +archive()
    +add_member(member)
    +remove_member(member)
}

class ProjectMember {
    +UUID id
    +UUID project_id
    +UUID user_id
    +string project_role
    +datetime added_at
    +change_role(role)
    +remove()
}

class Agent {
    +UUID id
    +UUID tenant_id
    +UUID project_id
    +string name
    +string description
    +AgentStatus status
    +UUID current_version_id
    +create_version(definition)
    +publish(version)
    +deprecate()
    +archive()
}

class AgentVersion {
    +UUID id
    +UUID agent_id
    +string version
    +string definition_hash
    +JSON definition
    +AgentVersionStatus status
    +datetime published_at
    +validate()
    +publish()
    +deprecate()
}

class AgentCapability {
    +UUID id
    +UUID agent_version_id
    +string capability_type
    +string capability_name
    +JSON configuration
    +validate()
}

class Execution {
    +UUID id
    +UUID tenant_id
    +UUID agent_id
    +UUID agent_version_id
    +UUID requested_by
    +string status
    +JSON input_data
    +JSON output_data
    +datetime started_at
    +datetime completed_at
    +start()
    +succeed(output)
    +fail(error)
    +cancel(reason)
    +request_approval()
}

class ExecutionStep {
    +UUID id
    +UUID execution_id
    +int sequence
    +string step_type
    +string status
    +JSON input_summary
    +JSON output_summary
    +datetime started_at
    +datetime completed_at
    +start()
    +complete(result)
    +fail(error)
}

class ToolDefinition {
    +UUID id
    +string name
    +string version
    +string tool_type
    +string operation_type
    +string risk_level
    +string status
    +JSON input_schema
    +JSON output_schema
    +int timeout_seconds
    +validate()
    +activate()
    +disable()
    +deprecate()
}

class ToolInvocation {
    +UUID id
    +UUID execution_id
    +UUID tenant_id
    +UUID agent_id
    +UUID tool_definition_id
    +string tool_version
    +string resource_identifier
    +JSON arguments
    +datetime requested_at
    +validate()
}

class AuthorizationDecision {
    +UUID id
    +string effect
    +string policy_id
    +string reason_code
    +string reason
    +datetime evaluated_at
    +is_allowed()
    +requires_approval()
}

class ApprovalRequest {
    +UUID id
    +UUID tenant_id
    +UUID execution_id
    +UUID invocation_id
    +string status
    +string risk_level
    +datetime requested_at
    +datetime expires_at
    +approve(decision)
    +reject(reason)
    +expire()
    +cancel()
}

class ApprovalDecision {
    +UUID id
    +UUID approval_request_id
    +UUID decided_by
    +string decision
    +string reason
    +datetime decided_at
}

class IntegrationConnection {
    +UUID id
    +UUID tenant_id
    +string name
    +string provider_type
    +string status
    +string credential_reference
    +JSON configuration
    +activate()
    +disable()
    +test_connection()
    +rotate_credentials()
}

class ModelProvider {
    +UUID id
    +string name
    +string provider_type
    +string status
    +activate()
    +disable()
}

class ModelDeployment {
    +UUID id
    +UUID provider_id
    +string model_name
    +string deployment_name
    +string endpoint_reference
    +string status
    +activate()
    +disable()
}

class UsageRecord {
    +UUID id
    +UUID tenant_id
    +UUID execution_id
    +string usage_type
    +decimal quantity
    +string unit
    +datetime recorded_at
    +validate()
}

class CostRecord {
    +UUID id
    +UUID tenant_id
    +UUID usage_record_id
    +decimal amount
    +string currency
    +datetime calculated_at
    +calculate()
}

class AuditEvent {
    +UUID id
    +UUID tenant_id
    +string actor_id
    +string event_type
    +string resource_type
    +string resource_id
    +string correlation_id
    +JSON metadata
    +datetime occurred_at
    +record()
}

Tenant "1" --> "0..*" Membership
User "1" --> "0..*" Membership
Membership "0..*" --> "0..*" Role
Role "1" --> "0..*" Permission

Tenant "1" --> "0..*" Project
Project "1" --> "0..*" ProjectMember
User "1" --> "0..*" ProjectMember

Tenant "1" --> "0..*" Agent
Project "0..1" --> "0..*" Agent
Agent "1" *-- "1..*" AgentVersion
AgentVersion "1" *-- "0..*" AgentCapability

Agent "1" --> "0..*" Execution
AgentVersion "1" --> "0..*" Execution
Execution "1" *-- "0..*" ExecutionStep
Execution "1" --> "0..*" ToolInvocation

ToolDefinition "1" --> "0..*" ToolInvocation
ToolInvocation "1" --> "0..1" AuthorizationDecision
ToolInvocation "1" --> "0..*" ApprovalRequest

Execution "1" --> "0..*" ApprovalRequest
ApprovalRequest "1" *-- "0..*" ApprovalDecision

Tenant "1" --> "0..*" IntegrationConnection
ModelProvider "1" --> "0..*" ModelDeployment

Execution "1" --> "0..*" UsageRecord
UsageRecord "1" --> "0..*" CostRecord

Tenant "1" --> "0..*" AuditEvent
```

**Diagram interpretation:**

- `*--` indicates composition: the owning aggregate controls the lifecycle of the contained object.
- `-->` indicates an association.
- `1`, `0..1`, `0..*`, and `1..*` represent multiplicities.
- The diagram is a logical model; some associations will be represented by identifiers and repository queries rather than ORM object references.

## 5. Identity and access management model

### 5.1 Tenant

**Responsibility:** Represent an enterprise organization or isolated customer environment.

Important attributes:

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Tenant identifier |
| name | string | Display name |
| slug | string | Unique tenant key |
| status | TenantStatus | Lifecycle status |
| settings | JSON | Tenant configuration |
| created_at | datetime | Creation timestamp |

Operations:

- `activate()`
- `suspend(reason)`
- `update_settings(settings)`

Constraints:

- Tenant identifiers are immutable.
- Tenant-owned data must include tenant scope.
- Tenant suspension must prevent new protected operations.
- Cross-tenant access must be denied by default.

### 5.2 User

Represents a human user provisioned through an enterprise identity provider.

A user is not itself a tenant administrator or platform administrator. Those privileges are derived from trusted platform membership and authorization policies.

### 5.3 Membership

Represents the relationship between a user and a tenant.

A user can belong to multiple tenants, and a tenant can have multiple users.

The membership is the correct place to associate tenant-scoped roles.

### 5.4 Role and Permission

Roles group permissions. Permissions describe allowed actions against resources.

The platform should support both RBAC and ABAC:

- RBAC establishes baseline access.
- ABAC evaluates contextual attributes such as tenant, resource, agent, environment, operation, and risk level.

Do not treat a role name as sufficient authorization for sensitive tool execution.

## 6. Agent management model

### 6.1 Agent

The `Agent` aggregate root represents the logical agent identity.

It owns its version history and controls lifecycle operations.

Example lifecycle:

```text
DRAFT → ACTIVE → DEPRECATED → ARCHIVED
```

An agent may have multiple immutable versions.

### 6.2 AgentVersion

Represents a specific executable definition of an agent.

Important attributes:

- Agent ID.
- Semantic version.
- Definition document.
- Definition hash.
- Framework configuration.
- Model requirements.
- Declared capabilities.
- Publication timestamp.

A published version must not be modified in place.

If the definition changes, create a new version.

### 6.3 AgentCapability

Describes a declared capability, such as:

- Tool requirement.
- Model requirement.
- Knowledge source.
- Workflow capability.
- Execution constraint.

**Security rule:** AgentCapability is declarative metadata, not an authorization grant.

Actual permissions must be evaluated by the authorization subsystem at execution time.

## 7. Execution domain model

### 7.1 Execution

Represents one request to execute a specific agent version.

Suggested lifecycle:

```text
QUEUED
  → RUNNING
  → SUCCEEDED

RUNNING
  → FAILED
  → CANCELLED
  → WAITING_FOR_APPROVAL
  → TIMED_OUT
```

The final state must be terminal, except where the model explicitly supports a controlled resume operation.

Key invariants:

- An execution references an immutable agent version.
- Tenant context is established by trusted application code.
- The requesting identity is preserved.
- Execution state transitions are validated.
- Cancellation and timeout must be distinguishable.
- Output and error data must be subject to data-classification and retention policies.

### 7.2 ExecutionStep

Represents an observable unit of work inside an execution.

Examples:

- Agent initialization.
- Model request.
- Tool invocation.
- Validation.
- Human approval wait.
- Final response generation.

ExecutionStep is owned by Execution and should not independently control the parent execution lifecycle.

### 7.3 ExecutionContext

This is a runtime value object, not a persistent aggregate.

Suggested fields:

```python
@dataclass(frozen=True)
class ExecutionContext:
    execution_id: UUID
    tenant_id: UUID
    agent_id: str
    agent_version: SemVer
    identity: IdentityContext
    correlation_id: str
    created_at: datetime
```

It must be created by trusted platform code. An agent cannot modify its tenant, identity, or authorization context.

## 8. Tool management model

### 8.1 ToolDefinition

Represents a registered tool and a specific version.

Examples:

- `github.repository.get`
- `gitlab.issue.create`
- `database.query.execute`
- `mcp.document.search`
- `enterprise.ticket.create`
- `internal.catalog.lookup`

Important fields:

- Tool identifier.
- Version.
- Type.
- Operation type.
- Risk level.
- Input JSON Schema.
- Output JSON Schema.
- Timeout.
- Output-size limit.
- Approval requirement.
- Lifecycle status.

A tool definition is configuration, not executable code.

### 8.2 ToolInvocation

Represents one request to invoke a registered tool.

It must include trusted execution and agent context.

The agent may provide arguments, but the platform must establish:

- Tenant ID.
- Execution ID.
- Agent ID and version.
- Tool ID and version.
- Resource identifier.
- Correlation ID.

### 8.3 ToolAdapter interface

Adapters are infrastructure implementations, not domain entities.

```python
from typing import Any, Protocol

class ToolAdapter(Protocol):
    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]:
        ...

    async def health_check(self) -> bool:
        ...
```

Implementations include:

- HTTPToolAdapter.
- MCPToolAdapter.
- PostgreSQLToolAdapter.
- GitHubToolAdapter.
- GitLabToolAdapter.
- EnterpriseApplicationAdapter.
- InternalServiceAdapter.

All adapters are invoked through the Tool Execution Gateway.

No agent should instantiate or directly access a provider SDK.

## 9. Authorization and approval model

### 9.1 AuthorizationDecision

Represents the outcome of evaluating an invocation against applicable policies.

Possible effects:

- ALLOW
- DENY
- REQUIRE_APPROVAL

Authorization decisions should preserve:

- Policy identifier and version.
- Decision reason code.
- Evaluation timestamp.
- Relevant resource and action references.

Sensitive policy internals must not be exposed to agents.

### 9.2 ApprovalRequest

Represents a request for human authorization before a protected operation.

A request can reference an execution and, optionally, a particular tool invocation.

Lifecycle:

```text
PENDING → APPROVED
PENDING → REJECTED
PENDING → EXPIRED
PENDING → CANCELLED
```

### 9.3 ApprovalDecision

Records the decision made by an authorized human approver.

An approval is not a permanent permission grant.

It must be bound to the relevant execution, invocation, tenant, resource, and approved action. Changes to those parameters require a new authorization evaluation and potentially a new approval.

## 10. Integration and model management

### 10.1 IntegrationConnection

Represents a trusted connection to an external enterprise system.

Examples:

- GitHub Enterprise.
- GitLab.
- ServiceNow.
- Jira.
- Salesforce.
- Internal REST services.
- MCP servers.

The entity stores configuration references, not plaintext credentials.

Suggested credential handling:

```text
IntegrationConnection
    └── CredentialReference
            └── External Secrets Manager
```

The actual credential resolution belongs to infrastructure services.

### 10.2 ModelProvider and ModelDeployment

`ModelProvider` identifies a model provider.

`ModelDeployment` identifies a specific model or deployment exposed by that provider.

Examples include managed cloud model deployments and enterprise-hosted models.

Model access must go through the LLM Gateway.

The domain model must not contain provider API keys.

## 11. Audit and FinOps model

### 11.1 AuditEvent

Represents an immutable record of an important platform event.

Examples:

- Agent published.
- Execution started.
- Authorization denied.
- Tool invoked.
- Approval granted.
- Integration changed.
- Tenant suspended.

Audit events should include actor, tenant, event type, resource, correlation ID, and timestamp.

They should not contain plaintext secrets, unrestricted tool arguments, or sensitive model prompts by default.

Audit persistence should be append-only from the application's perspective, with appropriate retention and integrity controls.

### 11.2 UsageRecord

Records consumption associated with an execution.

Examples:

- Input tokens.
- Output tokens.
- Model calls.
- Tool calls.
- Execution duration.
- Storage consumption.

### 11.3 CostRecord

Represents a monetary valuation of usage.

Keep usage measurement separate from cost calculation because provider pricing and internal chargeback policies can change independently.

## 12. Inheritance and interface design

Foundry should use inheritance selectively. Prefer composition and protocols for most extension points.

### 12.1 Identity abstraction

A possible runtime identity hierarchy is:

```mermaid
classDiagram
direction TB

class Principal {
    <<abstract>>
    +string subject_id
    +UUID tenant_id
    +PrincipalType principal_type
}

class HumanPrincipal {
    +string external_subject
    +string email
}

class ServicePrincipal {
    +string service_name
    +string client_id
}

class AgentPrincipal {
    +string agent_id
    +string agent_version
    +UUID execution_id
}

Principal <|-- HumanPrincipal
Principal <|-- ServicePrincipal
Principal <|-- AgentPrincipal
```

This is a conceptual runtime abstraction. Do not assume all identities are persisted as subclasses of a single database table.

An agent's identity is distinct from the human who requested its execution.

### 12.2 Tool adapter abstraction

```mermaid
classDiagram
direction LR

class ToolAdapter {
    <<interface>>
    +execute(invocation) dict
    +health_check() bool
}

class HTTPToolAdapter
class MCPToolAdapter
class PostgreSQLToolAdapter
class GitHubToolAdapter
class GitLabToolAdapter
class EnterpriseApplicationAdapter
class InternalServiceAdapter

ToolAdapter <|.. HTTPToolAdapter
ToolAdapter <|.. MCPToolAdapter
ToolAdapter <|.. PostgreSQLToolAdapter
ToolAdapter <|.. GitHubToolAdapter
ToolAdapter <|.. GitLabToolAdapter
ToolAdapter <|.. EnterpriseApplicationAdapter
ToolAdapter <|.. InternalServiceAdapter
```

These are adapter implementations. They belong in infrastructure or integration packages, not in the core domain package.

### 12.3 Repository interfaces

Repositories should be expressed as interfaces or protocols:

```python
class AgentRepository(Protocol):
    async def get(self, agent_id: UUID) -> Agent | None:
        ...

    async def save(self, agent: Agent) -> None:
        ...

class ExecutionRepository(Protocol):
    async def get(self, execution_id: UUID) -> Execution | None:
        ...

    async def save(self, execution: Execution) -> None:
        ...
```

Concrete implementations, such as SQLAlchemy repositories, belong in infrastructure.

## 13. Aggregate boundaries

Aggregate boundaries define where transactional consistency is enforced.

| Aggregate root | Owned objects | Main invariant |
|---|---|---|
| Tenant | Tenant settings | Tenant lifecycle and identity |
| Membership | Membership role assignments | Valid tenant membership |
| Project | Project-level configuration | Project lifecycle |
| Agent | Agent versions | Version and publication lifecycle |
| Execution | Execution steps | Consistent execution state |
| ToolDefinition | Tool configuration | Valid immutable tool versions |
| ApprovalRequest | Approval decisions | Valid approval lifecycle |
| IntegrationConnection | Connection configuration | Valid connection lifecycle |

Important distinction:

An association in a class diagram does not automatically imply that one aggregate should load and own another aggregate.

For example, Execution references AgentVersion by ID. It should not own the agent's version history.

## 14. Multiplicity and relationship rules

| Relationship | Multiplicity | Explanation |
|---|---|---|
| Tenant → Membership | 1 to 0..* | A tenant has many memberships |
| User → Membership | 1 to 0..* | A user can join multiple tenants |
| Membership ↔ Role | 0..* to 0..* | Memberships can have multiple roles |
| Tenant → Project | 1 to 0..* | Projects belong to one tenant |
| Project → ProjectMember | 1 to 0..* | Project has members |
| Tenant → Agent | 1 to 0..* | Agent belongs to one tenant |
| Agent → AgentVersion | 1 to 1..* | Agent has version history |
| AgentVersion → AgentCapability | 1 to 0..* | Version declares capabilities |
| Agent → Execution | 1 to 0..* | Agent has executions |
| AgentVersion → Execution | 1 to 0..* | Version can be executed many times |
| Execution → ExecutionStep | 1 to 0..* | Execution has steps |
| Execution → ToolInvocation | 1 to 0..* | Execution may invoke tools |
| ToolDefinition → ToolInvocation | 1 to 0..* | Tool can be invoked many times |
| ToolInvocation → ApprovalRequest | 1 to 0..* | Invocation can have approval history |
| Execution → ApprovalRequest | 1 to 0..* | Execution may require approvals |
| ModelProvider → ModelDeployment | 1 to 0..* | Provider exposes deployments |
| Execution → UsageRecord | 1 to 0..* | Execution produces usage records |
| UsageRecord → CostRecord | 1 to 0..* | Usage can have multiple valuations |

## 15. Domain enums and value objects

### 15.1 Main enums

| Enum | Values |
|---|---|
| TenantStatus | ACTIVE, SUSPENDED, DEACTIVATED |
| UserStatus | ACTIVE, INACTIVE, BLOCKED |
| MembershipStatus | ACTIVE, SUSPENDED, REVOKED |
| ProjectStatus | ACTIVE, ARCHIVED |
| AgentStatus | DRAFT, ACTIVE, DEPRECATED, ARCHIVED |
| AgentVersionStatus | DRAFT, VALIDATED, PUBLISHED, DEPRECATED |
| ExecutionStatus | QUEUED, RUNNING, WAITING_FOR_APPROVAL, SUCCEEDED, FAILED, CANCELLED, TIMED_OUT |
| ToolStatus | DRAFT, ACTIVE, DISABLED, DEPRECATED |
| ToolRiskLevel | LOW, MEDIUM, HIGH, CRITICAL |
| AuthorizationEffect | ALLOW, DENY, REQUIRE_APPROVAL |
| ApprovalStatus | PENDING, APPROVED, REJECTED, EXPIRED, CANCELLED |
| IntegrationStatus | DRAFT, ACTIVE, DISABLED, ERROR |

### 15.2 Value objects

| Value object | Main fields | Purpose |
|---|---|---|
| SemVer | major, minor, patch, prerelease | Version identity |
| IdentityContext | subject, tenant, roles, scopes | Trusted runtime identity |
| ExecutionContext | execution, agent, tenant, identity | Execution boundary |
| ResourceReference | resource_type, resource_id | Typed resource identity |
| CorrelationContext | correlation_id, trace_id | Request correlation |
| CredentialReference | provider, secret_reference | External secret locator |
| ModelParameters | temperature, max_tokens, top_p | Model request configuration |
| TokenUsage | input_tokens, output_tokens | Model consumption |
| Money | amount, currency | Monetary values |
| TimeRange | starts_at, ends_at | Bounded time interval |

Value objects should be immutable and validated at construction.

## 16. Application services and their dependencies

Application services coordinate domain operations. They are not domain entities and should not be represented as owned objects in aggregate relationships.

| Application service | Main responsibility | Dependencies |
|---|---|---|
| TenantService | Tenant lifecycle | TenantRepository |
| MembershipService | User membership | UserRepository, MembershipRepository |
| ProjectService | Project operations | ProjectRepository |
| AgentCatalogService | Agent lifecycle and versions | AgentRepository, AgentValidator |
| AgentExecutionService | Start and manage execution | AgentRepository, ExecutionRepository, AgentExecutor |
| ToolCatalogService | Tool registration and lifecycle | ToolRegistry |
| ToolExecutionGateway | Validate, authorize, execute tools | ToolRegistry, AuthorizationService, ToolAdapterRegistry |
| AuthorizationService | Policy evaluation | PolicyRepository, PermissionRepository |
| ApprovalService | Approval lifecycle | ApprovalRepository |
| IntegrationService | Connection lifecycle | IntegrationRepository, CredentialResolver |
| LLMGateway | Model request routing | ModelProviderRegistry, CredentialResolver |
| AuditService | Audit recording | AuditRepository |
| UsageService | Usage metering | UsageRepository |
| CostCalculationService | Cost calculation | PricingRepository, UsageRepository |

A simplified application dependency flow:

```mermaid
flowchart TD
    API[API Layer]
    APP[Application Services]
    DOMAIN[Domain Model and Contracts]
    PORTS[Repository and Gateway Interfaces]
    INFRA[Infrastructure Implementations]
    EXT[Enterprise Systems and Providers]

    API --> APP
    APP --> DOMAIN
    APP --> PORTS
    INFRA -.implements.-> PORTS
    INFRA --> EXT
```

## 17. Persistence considerations

The logical class model should map to relational persistence without forcing a one-to-one correspondence between every class and table.

Recommended persistence approach:

- UUID primary keys for entities.
- Explicit `tenant_id` on tenant-scoped records.
- Foreign keys for persistent associations.
- Unique constraints for tenant-scoped names and version identifiers.
- JSONB for validated, versioned definitions and flexible configuration.
- Timezone-aware timestamps.
- Append-only audit records.
- Database constraints for critical invariants.
- PostgreSQL Row-Level Security where appropriate.

For example:

```text
agents
  id
  tenant_id
  project_id
  name
  status
  current_version_id

agent_versions
  id
  agent_id
  version
  definition
  definition_hash
  status
  published_at

executions
  id
  tenant_id
  agent_id
  agent_version_id
  requested_by
  status
  input_data
  output_data
  started_at
  completed_at
```

Do not store plaintext credentials in integration tables.

## 18. Security invariants

The domain model must preserve these security properties:

1. Tenant ownership is explicit and validated.
2. Tenant context comes from trusted authentication and application context.
3. Agent definitions cannot grant permissions.
4. Tool invocations cannot establish their own authorization context.
5. Tool authorization occurs before adapter execution.
6. Approval decisions are bound to the exact protected operation.
7. Agent versions and published tool versions are immutable.
8. Credentials are referenced, not embedded in domain objects.
9. Audit events must not expose secrets or unrestricted sensitive payloads.
10. Authorization failures and policy-service outages fail closed for protected operations.
11. Resource-level authorization must be checked against the actual target resource.
12. Cross-tenant object references must be rejected.

## 19. Recommended backend package mapping

Preserve the existing Python package name `agent_harness`.

```text
backend/src/agent_harness/
├── domains/
│   ├── identity/
│   │   ├── entities/
│   │   ├── value_objects/
│   │   ├── repositories.py
│   │   └── services/
│   ├── tenants/
│   ├── projects/
│   ├── agents/
│   ├── executions/
│   ├── tools/
│   ├── authorization/
│   ├── approvals/
│   ├── integrations/
│   ├── models/
│   ├── audit/
│   └── usage/
├── application/
│   ├── commands/
│   ├── queries/
│   ├── services/
│   └── workflows/
├── infrastructure/
│   ├── database/
│   │   ├── models/
│   │   ├── repositories/
│   │   └── mappings/
│   ├── messaging/
│   ├── cache/
│   └── storage/
└── integrations/
    ├── llm/
    ├── tools/
    └── enterprise/
```

This is a logical mapping. Existing packages should be extended incrementally rather than reorganized wholesale.

## 20. Architecture decisions

| ID | Decision | Rationale |
|---|---|---|
| CAD-CLS-001 | Use aggregate roots for transactional consistency | Prevent uncontrolled state mutation |
| CAD-CLS-002 | Separate Agent and AgentVersion | Preserve immutable execution definitions |
| CAD-CLS-003 | Separate ToolDefinition and ToolInvocation | Distinguish capability configuration from execution |
| CAD-CLS-004 | Separate authorization from agent capability declarations | Prevent self-granted permissions |
| CAD-CLS-005 | Model approval as an independent lifecycle | Support human governance and traceability |
| CAD-CLS-006 | Keep ExecutionContext as a runtime value object | Avoid persisting transient security context as an entity |
| CAD-CLS-007 | Use protocols for infrastructure boundaries | Maintain framework and provider independence |
| CAD-CLS-008 | Use composition over deep inheritance | Reduce coupling and improve extensibility |
| CAD-CLS-009 | Preserve explicit tenant ownership | Support isolation and authorization |
| CAD-CLS-010 | Separate usage from cost | Allow pricing changes without rewriting usage history |

## 21. Definition of Done

The class model is ready to guide implementation when:

- [ ] All primary bounded contexts have identified aggregate roots.
- [ ] Entities have stable identifiers and clear responsibilities.
- [ ] Value objects are distinguished from entities.
- [ ] Aggregate boundaries and ownership are documented.
- [ ] Relationships and multiplicities are reviewed.
- [ ] Agent and tool version immutability is enforced.
- [ ] Authorization and approval are modeled independently.
- [ ] Tenant isolation is reflected in the model.
- [ ] Domain contracts do not depend on infrastructure.
- [ ] The class model is consistent with the component, package, and use case diagrams.

## 22. Final architectural recommendation

Foundry should use a **domain-oriented modular monolith with explicit aggregate boundaries and protocol-based extension points**.

The most important distinction is between:

- **What an agent is allowed to declare:** AgentVersion and AgentCapability.
- **What the platform allows it to do:** Permission and Policy.
- **What it actually requests:** ToolInvocation.
- **What the platform authorizes:** AuthorizationDecision.
- **What requires human intervention:** ApprovalRequest and ApprovalDecision.
- **What actually executes the operation:** ToolExecutionGateway and ToolAdapter.

This separation is foundational to building an enterprise-grade agent execution platform that remains secure, auditable, extensible, and independent of specific agent frameworks or external providers.
