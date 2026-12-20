# Foundry — Data Flow and Trust Boundary Architecture

**Document ID:** ARC-DF-001  
**Architecture level:** Logical and Security Architecture  
**Status:** Architecture baseline  
**Scope:** Data flows, trust boundaries, sensitive data, security controls, and information lifecycle

---

# 1. Purpose

This document defines:

- How data moves through Foundry.
- Which components create, process, store, and transmit data.
- Where trust boundaries exist.
- How identities and credentials are propagated.
- How agent prompts and responses are handled.
- How tool arguments and results are controlled.
- How enterprise data is protected.
- How execution artifacts and audit records are stored.
- How data classification and retention are enforced.

The objective is to establish a secure data-flow architecture before implementing production integrations.

# 2. Core security principles

Foundry adopts the following principles:

| Principle | Architectural requirement |
|---|---|
| Zero trust | Every boundary crossing requires explicit validation. |
| Least privilege | Every identity receives only the access required for its task. |
| Default deny | Unapproved access is rejected. |
| Tenant isolation | Data must never cross tenant boundaries without explicit authorization. |
| Credential isolation | Agents and LLMs never receive infrastructure credentials directly. |
| Controlled execution | Tool operations pass through the Tool Execution Gateway. |
| Controlled model access | Model operations pass through the LLM Gateway. |
| Data minimization | Only necessary information is transmitted to external providers. |
| Explicit trust | External content is treated as untrusted data. |
| Auditability | Security-sensitive operations produce traceable events. |
| Defense in depth | Security is enforced at multiple independent layers. |

# 3. System context and trust zones

Foundry is divided into six logical trust zones.

## 3.1 Trust Zone T0 — User and External Actors

Contains:

- Human users.
- Administrators.
- Enterprise applications.
- External API consumers.
- External identity providers.

Trust characteristics:

- User input is untrusted.
- External API payloads are untrusted.
- Authentication tokens must be validated.
- External identities must be mapped to platform identities and tenant membership.

## 3.2 Trust Zone T1 — Public Application Edge

Contains:

- DNS and ingress.
- Reverse proxy or API gateway.
- TLS termination.
- Web application delivery.
- API rate limiting.
- Request-size enforcement.

Trust characteristics:

- Internet-facing.
- No direct access to internal services.
- Authentication and request validation required.
- Only approved routes are exposed.

## 3.3 Trust Zone T2 — Foundry Control Plane

Contains:

- API services.
- Identity and authorization.
- Agent management.
- Project management.
- Execution management.
- Governance and approvals.
- Administrative services.

Trust characteristics:

- Authenticated service-to-service communication.
- Tenant-scoped authorization.
- No direct provider credential exposure to agents.
- Sensitive operations require policy enforcement.

## 3.4 Trust Zone T3 — Agent Execution Plane

Contains:

- Agent Runtime.
- Framework adapters.
- Execution workers.
- Context management.
- Workflow execution.
- LLM Gateway.
- Tool Execution Gateway.

Trust characteristics:

- Agent execution is isolated from control-plane administration.
- Agent definitions are not permission grants.
- Tool access is mediated.
- Execution data is scoped to a specific tenant and execution.
- Untrusted model output cannot directly execute privileged operations.

## 3.5 Trust Zone T4 — Integration and Infrastructure Plane

Contains:

- GitHub and GitLab adapters.
- MCP clients.
- Database adapters.
- Enterprise application adapters.
- Internal service adapters.
- PostgreSQL.
- Redis.
- RabbitMQ.
- Object storage.
- Secrets manager.

Trust characteristics:

- Network access is restricted.
- Credentials are resolved by trusted infrastructure.
- Provider connections are configured administratively.
- Tenant context is propagated and enforced.
- Service identities are independently authenticated.

## 3.6 Trust Zone T5 — External Enterprise and AI Systems

Contains:

- LLM providers.
- GitHub and GitLab.
- Enterprise SaaS platforms.
- Customer databases.
- Internal enterprise APIs.
- External MCP servers.

Trust characteristics:

- Outside Foundry's direct security control.
- Responses are untrusted.
- Credentials are scoped to the relevant integration.
- External operations require explicit authorization.

# 4. High-level Data Flow Diagram

```mermaid
flowchart TB
    USER["Human User"]
    IDP["Enterprise Identity Provider"]

    subgraph T1["T1 — Public Application Edge"]
        UI["React Frontend"]
        API["API Gateway / FastAPI"]
    end

    subgraph T2["T2 — Foundry Control Plane"]
        IAM["Identity and Authorization"]
        PROJECT["Project Management"]
        AGENT["Agent Management"]
        EXEC["Execution Management"]
        APPROVAL["Approval Service"]
    end

    subgraph T3["T3 — Agent Execution Plane"]
        WORKER["Execution Worker"]
        RUNTIME["Agent Runtime"]
        LLMG["LLM Gateway"]
        TOOLG["Tool Execution Gateway"]
    end

    subgraph T4["T4 — Integration and Infrastructure"]
        CREDENTIAL["Credential Resolver"]
        ADAPTERS["Enterprise Tool Adapters"]
        DB[("PostgreSQL")]
        CACHE[("Redis")]
        QUEUE[("RabbitMQ")]
        STORAGE[("Object Storage")]
        AUDIT["Audit and Telemetry"]
    end

    subgraph T5["T5 — External Systems"]
        LLM["LLM Provider"]
        GH["GitHub / GitLab"]
        ENTERPRISE["Enterprise Applications"]
        MCP["MCP Servers"]
        CUSTOMERDB["Customer Databases"]
    end

    USER -->|"HTTPS / user input"| UI
    UI -->|"Authenticated API request"| API
    API -->|"Token validation"| IDP
    API --> IAM

    API --> PROJECT
    API --> AGENT
    API --> EXEC

    PROJECT --> DB
    AGENT --> DB
    EXEC --> DB
    EXEC -->|"Execution command"| QUEUE

    QUEUE --> WORKER
    WORKER --> RUNTIME

    RUNTIME --> LLMG
    LLMG --> CREDENTIAL
    LLMG -->|"Minimized prompt"| LLM

    RUNTIME --> TOOLG
    TOOLG --> APPROVAL
    TOOLG --> CREDENTIAL
    TOOLG --> ADAPTERS

    ADAPTERS --> GH
    ADAPTERS --> ENTERPRISE
    ADAPTERS --> MCP
    ADAPTERS --> CUSTOMERDB

    WORKER --> STORAGE
    RUNTIME --> CACHE

    API --> AUDIT
    WORKER --> AUDIT
    TOOLG --> AUDIT
    LLMG --> AUDIT
```

**Important:** The diagram represents logical data paths. The exact deployment and network topology may differ. In particular, the LLM Gateway and Tool Execution Gateway may initially run in the same backend deployment while retaining separate logical security boundaries.

# 5. Main data-flow scenarios

## 5.1 User authentication and authorization

```mermaid
sequenceDiagram
    actor User
    participant UI as Frontend
    participant API as API
    participant IDP as Identity Provider
    participant IAM as Authorization Service

    User->>UI: Submit login
    UI->>IDP: Authenticate
    IDP-->>UI: Authentication token
    UI->>API: API request + token
    API->>API: Validate token
    API->>IAM: Resolve identity and permissions
    IAM-->>API: Authorization decision
    API->>API: Create trusted request context
    API-->>UI: Authorized response
```

Security controls:

1. Validate JWT signature and allowed algorithm.
2. Validate issuer, audience, expiration, and required claims.
3. Resolve tenant membership using trusted platform data.
4. Apply RBAC and ABAC policies.
5. Reject unauthorized resource access.
6. Do not trust client-provided tenant identifiers.
7. Record security-relevant authentication and authorization events.

The browser token must not be forwarded indiscriminately to workers or external integrations.

## 5.2 Agent execution

```mermaid
sequenceDiagram
    actor User
    participant API as Control Plane
    participant DB as PostgreSQL
    participant Q as Execution Queue
    participant W as Worker
    participant R as Agent Runtime
    participant L as LLM Gateway
    participant P as LLM Provider

    User->>API: Request agent execution
    API->>API: Authenticate and authorize
    API->>DB: Validate agent and persist execution
    API->>Q: Publish execution command
    API-->>User: Execution accepted

    Q->>W: Deliver command
    W->>DB: Load trusted execution context
    W->>R: Start execution
    R->>L: Submit LLM request
    L->>L: Apply model policy
    L->>P: Send minimized prompt
    P-->>L: Model response
    L-->>R: Normalized response

    R->>W: Execution result
    W->>DB: Persist execution outcome
    W-->>API: Publish execution event
```

Security controls:

- The execution command contains identifiers, not arbitrary authorization claims.
- The worker reloads or validates durable execution state.
- Agent ID and version are resolved from trusted platform data.
- Tenant ID comes from the persisted, validated execution context.
- The model receives only approved prompt context.
- Model output is treated as untrusted.
- Execution state transitions are validated.
- Duplicate messages are handled idempotently.

## 5.3 LLM request and response

```mermaid
flowchart TB
    A["Agent Runtime"]
    B["LLM Gateway"]
    C["Request Validation"]
    D["Model Policy Evaluation"]
    E["Data Minimization"]
    F["Credential Resolver"]
    G["Provider Adapter"]
    H["External LLM Provider"]
    I["Response Validation"]
    J["Usage Metering"]
    K["Agent Runtime"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

The LLM Gateway must enforce:

- Allowed providers and model aliases.
- Tenant-specific model access.
- Input and output token limits.
- Data classification restrictions.
- Provider-specific retention and processing policies.
- Credential isolation.
- Request timeout and controlled retry.
- Usage and cost recording.

The LLM provider must never receive:

- Platform database credentials.
- Raw enterprise service credentials.
- Internal authorization tokens.
- Unnecessary tenant information.
- Hidden system secrets.

Model output must be validated before being consumed by sensitive downstream operations.

## 5.4 Tool execution

```mermaid
sequenceDiagram
    participant R as Agent Runtime
    participant TG as Tool Execution Gateway
    participant REG as Tool Registry
    participant AUTH as Authorization Service
    participant AP as Approval Service
    participant CR as Credential Resolver
    participant AD as Tool Adapter
    participant EXT as External System
    participant AUD as Audit Service

    R->>TG: Submit tool invocation
    TG->>REG: Resolve exact tool version
    REG-->>TG: Tool definition

    TG->>TG: Validate input
    TG->>AUTH: Authorize identity and action
    AUTH-->>TG: Authorization decision

    alt Denied
        TG->>AUD: Record rejection
        TG-->>R: Rejected
    else Approval required
        TG->>AP: Create approval request
        TG->>AUD: Record approval request
        TG-->>R: Approval required
    else Allowed
        TG->>CR: Resolve integration credential
        CR-->>TG: Scoped credential
        TG->>AD: Execute validated invocation
        AD->>EXT: External operation
        EXT-->>AD: External response
        AD-->>TG: Normalized result
        TG->>TG: Validate output
        TG->>AUD: Record outcome
        TG-->>R: Execution result
    end
```

Mandatory security invariants:

1. The agent cannot select arbitrary integration URLs.
2. The agent cannot select credentials.
3. The agent cannot grant itself permissions.
4. Authorization precedes adapter execution.
5. Approval is bound to the exact requested action and resource.
6. Adapter output is untrusted input.
7. All sensitive operations are auditable.
8. Timeouts and ambiguous provider outcomes must be handled explicitly.

# 6. Trust Boundary Diagram

```mermaid
flowchart TB
    subgraph EXT["TB-01: External Trust Boundary"]
        USER["Users"]
        IDP["Identity Provider"]
        PROVIDERS["External Providers"]
    end

    subgraph EDGE["TB-02: Public Edge Boundary"]
        UI["Frontend"]
        API["API Gateway"]
    end

    subgraph CONTROL["TB-03: Control Plane Boundary"]
        AUTH["Authentication and Authorization"]
        MANAGEMENT["Management Services"]
        GOVERNANCE["Approval and Policy"]
    end

    subgraph EXECUTION["TB-04: Execution Boundary"]
        WORKER["Execution Workers"]
        RUNTIME["Agent Runtime"]
        LLM["LLM Gateway"]
        TOOL["Tool Execution Gateway"]
    end

    subgraph INFRA["TB-05: Infrastructure Boundary"]
        DB[("Database")]
        QUEUE[("Message Broker")]
        CACHE[("Cache")]
        VAULT[("Secrets Manager")]
        AUDIT[("Audit Storage")]
    end

    USER --> UI
    IDP --> API
    UI --> API
    API --> AUTH
    API --> MANAGEMENT
    MANAGEMENT --> GOVERNANCE
    MANAGEMENT --> QUEUE
    QUEUE --> WORKER
    WORKER --> RUNTIME
    RUNTIME --> LLM
    RUNTIME --> TOOL
    LLM --> VAULT
    TOOL --> VAULT
    TOOL --> PROVIDERS
    LLM --> PROVIDERS
    MANAGEMENT --> DB
    WORKER --> DB
    RUNTIME --> CACHE
    API --> AUDIT
    WORKER --> AUDIT
    TOOL --> AUDIT
```

## 6.1 Boundary enforcement matrix

| Boundary | Crossing data | Required controls |
|---|---|---|
| TB-01 External → Edge | User input, tokens, API payloads | TLS, validation, rate limits, authentication |
| TB-02 Edge → Control Plane | Identity and API requests | JWT validation, authorization, request context |
| TB-03 Control → Execution | Execution commands and context | Trusted identity, signed or authenticated service communication, schema validation |
| TB-04 Execution → Infrastructure | State, queue messages, cache entries | Service identity, tenant scoping, network policy |
| TB-04 Execution → External | Prompts, tool requests, credentials | Gateway enforcement, scoped credentials, egress control |
| TB-05 Infrastructure → Application | Stored data and messages | Integrity, access control, schema validation |

# 7. Data classification

Foundry must classify data before transmitting it to another trust zone.

## 7.1 Classification levels

| Level | Classification | Examples | Default handling |
|---|---|---|---|
| C0 | Public | Public documentation, published API descriptions | May be externally shared |
| C1 | Internal | Platform configuration, non-sensitive operational metadata | Internal access |
| C2 | Confidential | Project requirements, architecture documents, business records | Restricted access |
| C3 | Restricted | Credentials, access tokens, private keys, highly sensitive customer data | Strong isolation; never sent to LLMs by default |

## 7.2 Data handling matrix

| Data type | Classification | Storage | External transmission |
|---|---|---|---|
| Agent definitions | C1/C2 | PostgreSQL | Only approved portions |
| Project requirements | C2 | PostgreSQL / object storage | Policy-controlled |
| Agent prompts | Depends on content | Restricted execution storage | Minimized and policy-controlled |
| Model responses | Depends on content | Execution storage | No automatic onward transmission |
| Tool arguments | Depends on resource | Restricted execution storage | Approved adapter only |
| Tool results | Depends on provider data | Restricted execution storage | No unrestricted forwarding |
| Access tokens | C3 | Secrets manager or secure token cache | Only to intended recipient |
| Provider credentials | C3 | Secrets manager | Never to agent or model |
| Audit records | C1–C3 | Protected audit storage | Controlled access |
| Trace metadata | C1/C2 | Observability platform | Redacted and minimized |

Classification is determined by content and context, not simply by the component that produced it.

# 8. Sensitive data protection

## 8.1 Identity information

Sensitive identity data includes:

- User identifiers.
- Tenant membership.
- Roles and permissions.
- Authentication tokens.
- Service identity credentials.

Controls:

- JWT validation.
- Explicit identity mapping.
- Short-lived access tokens.
- Secure token storage.
- No token logging.
- No identity impersonation by agents.

## 8.2 Enterprise business data

Examples:

- Customer records.
- Financial information.
- Project documentation.
- Source code.
- Internal technical architecture.
- Business process data.

Controls:

- Tenant-scoped authorization.
- Resource-level access checks.
- Data minimization.
- Encryption in transit and at rest.
- Configurable retention.
- Provider-specific data-sharing policies.

## 8.3 Credentials and secrets

Examples:

- GitHub tokens.
- GitLab tokens.
- Database passwords.
- API keys.
- OAuth refresh tokens.
- Signing keys.

Controls:

- Centralized secrets manager.
- Reference-based credential resolution.
- Tenant-specific credential scope.
- Rotation and revocation.
- No storage in agent definitions.
- No inclusion in prompts, logs, traces, or execution outputs.

# 9. Prompt and context security

Prompt construction is a critical security boundary.

## 9.1 Trusted and untrusted inputs

| Input | Trust classification |
|---|---|
| Platform system instructions | Trusted platform configuration |
| Approved agent definition | Trusted, versioned configuration |
| User input | Untrusted |
| Retrieved documents | Untrusted |
| Tool output | Untrusted |
| External website content | Untrusted |
| LLM response | Untrusted |
| Authorization decision | Trusted only when produced by the authoritative policy service |

Trusted platform instructions and authorization decisions must never be overridden by user input, retrieved documents, or tool results.

## 9.2 Prompt injection defense

Foundry must assume external content may contain malicious instructions.

Controls:

1. Clearly separate trusted instructions from untrusted content.
2. Preserve provenance for retrieved content.
3. Do not allow retrieved text to modify system policies.
4. Never interpret content as authorization.
5. Validate structured model outputs.
6. Route sensitive actions through independent authorization.
7. Require approval for designated high-risk operations.
8. Limit agent capabilities independently of prompt instructions.

Prompt injection defenses reduce risk but do not replace deterministic authorization and execution controls.

# 10. Tenant isolation

Tenant isolation must be enforced at every relevant layer.

## 10.1 Application layer

Every tenant-owned resource query must include tenant context.

## 10.2 Database layer

PostgreSQL Row-Level Security should be used for appropriate tenant-owned tables.

Example:

```sql
ALTER TABLE platform.projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.projects FORCE ROW LEVEL SECURITY;

CREATE POLICY projects_tenant_isolation
ON platform.projects
USING (
    tenant_id = current_setting('app.tenant_id', true)::uuid
)
WITH CHECK (
    tenant_id = current_setting('app.tenant_id', true)::uuid
);
```

Important:

- Set tenant context transaction-locally.
- Use separate database roles and restricted privileges.
- Do not treat a caller-controlled session variable as a complete security boundary.
- Do not expose arbitrary SQL execution through agent tools.
- Test RLS with the actual production database role.

## 10.3 Object storage

Use tenant-scoped object keys:

```text
tenants/{tenant_id}/projects/{project_id}/documents/{document_id}
tenants/{tenant_id}/executions/{execution_id}/artifacts/{artifact_id}
```

Object identifiers must be authorized before access. A predictable object key is not an authorization mechanism.

## 10.4 Cache

Use tenant-scoped cache keys:

```text
tenant:{tenant_id}:project:{project_id}
tenant:{tenant_id}:execution:{execution_id}
```

Cache authorization-sensitive data carefully, and invalidate it when permissions change.

## 10.5 Messaging

Messages must contain tenant identifiers for routing and isolation, but message contents must not be treated as trusted authorization evidence.

Consumers must validate the execution record against durable platform state.

# 11. Data lifecycle

## 11.1 Data creation

Data enters Foundry through:

- User requests.
- API integrations.
- Agent definitions.
- Enterprise data sources.
- Tool results.
- LLM responses.

All incoming data must be validated and assigned provenance.

## 11.2 Data processing

Processing components must:

- Validate schemas.
- Enforce tenant scope.
- Apply data classification.
- Enforce access policy.
- Minimize transmitted data.
- Preserve correlation and provenance.

## 11.3 Data persistence

Persistence rules:

- PostgreSQL: structured platform and execution state.
- Object storage: large artifacts and documents.
- Redis: transient cache and coordination.
- RabbitMQ: asynchronous delivery.
- Audit storage: protected audit records.

Each store requires its own access policy and retention strategy.

## 11.4 Data deletion

Deletion must account for:

- Primary database records.
- Object storage artifacts.
- Cache entries.
- Search indexes, if introduced.
- Provider-side retained data, where applicable.
- Backups and snapshots.
- Audit records subject to legal retention.

Deletion must be governed by retention, legal, and compliance requirements. Audit records may need to remain even when ordinary business content is deleted.

# 12. Logging and telemetry security

Logging must support incident investigation without becoming a secondary source of sensitive data exposure.

Never log:

- Access tokens.
- API keys.
- Passwords.
- Private keys.
- Raw database connection strings.
- Unredacted sensitive prompt content.
- Unrestricted tool arguments or results.

Recommended log attributes:

```json
{
  "timestamp": "2026-12-20T12:00:00Z",
  "tenant_id": "tenant-reference",
  "execution_id": "execution-reference",
  "agent_id": "architecture-advisor",
  "correlation_id": "correlation-reference",
  "operation": "tool.execution",
  "outcome": "success",
  "duration_ms": 245
}
```

Use opaque identifiers where possible. Apply access controls to logs and traces, and define retention policies.

# 13. Network security architecture

Recommended production network zones:

```text
Internet
   |
   v
Public Ingress
   |
   v
Application Subnet
   |
   +---- Control Plane Services
   |
   +---- Execution Worker Subnet
   |
   +---- Integration Subnet
   |
   +---- Data Subnet
   |
   +---- Secrets Management
```

Network requirements:

- Database is not publicly accessible.
- Redis and RabbitMQ are not publicly accessible.
- Object storage is private.
- Worker egress is restricted.
- External API destinations are allowlisted.
- Internal service calls use authenticated service identities.
- Administrative interfaces require stronger access controls.
- Environment-specific secrets are isolated.
- Production and non-production environments are separated.

For external HTTP integrations, enforce DNS resolution and private-address restrictions to mitigate SSRF. Host allowlists alone are insufficient.

# 14. Threat and mitigation matrix

| Threat | Attack surface | Mitigation |
|---|---|---|
| Prompt injection | User and retrieved content | Instruction/data separation, independent authorization |
| Cross-tenant data leakage | API, DB, cache, storage | Tenant enforcement at every layer |
| Credential theft | Integration adapters | Secrets manager, scoped credentials |
| Unauthorized tool execution | Tool Gateway | Default-deny authorization |
| SSRF | HTTP and MCP adapters | Destination allowlists, DNS/IP validation, egress firewall |
| Replay attacks | API and messaging | Token validation, idempotency, expiry |
| Malicious tool output | External integrations | Schema validation and content treatment as untrusted |
| Privilege escalation | Agent definitions | Separate capability declarations from permission grants |
| Data exfiltration | LLM and external APIs | Classification, minimization, provider policies |
| Audit tampering | Audit infrastructure | Restricted append-only storage and integrity protection |
| Message forgery | Queue consumers | Broker ACLs, authenticated producers, durable-state verification |
| Denial of service | API, workers, gateways | Rate limits, quotas, bounded concurrency |
| Supply-chain compromise | Dependencies and adapters | Dependency scanning, pinning, artifact verification |

# 15. Security enforcement responsibility matrix

| Control | Primary owner | Enforcement point |
|---|---|---|
| Authentication | Identity | API boundary |
| Tenant membership | Identity | Identity resolution |
| Resource authorization | Security/Policy | Application service |
| Agent authorization | Security/Policy | Execution creation |
| Tool authorization | Security/Policy | Tool Execution Gateway |
| Model access policy | LLM Gateway | Model request |
| Data minimization | LLM Gateway | Provider boundary |
| Credential protection | Security Infrastructure | Credential Resolver |
| Approval | Governance | Before protected action |
| Tenant isolation | Each domain + DB | Query and persistence boundaries |
| Input validation | API and Domain | Data entry |
| Output validation | Gateways | External response boundary |
| Audit | Audit | Security-sensitive operation |
| Network isolation | Infrastructure | Network and workload boundaries |

# 16. Production security acceptance criteria

## Identity and access

- [ ] Authentication validates issuer, audience, signature, and token lifetime.
- [ ] Tenant membership is resolved from trusted data.
- [ ] Authorization uses RBAC and ABAC where appropriate.
- [ ] Service-to-service identity is authenticated.
- [ ] Workers cannot impersonate arbitrary users or tenants.

## Agent execution

- [ ] Agent definitions cannot grant permissions.
- [ ] Execution context is created by trusted platform code.
- [ ] Agent inputs and outputs are validated.
- [ ] Model outputs are treated as untrusted.
- [ ] Execution workers validate durable execution state.

## LLM security

- [ ] All model calls pass through LLM Gateway.
- [ ] Provider credentials remain isolated.
- [ ] Data classification is enforced.
- [ ] Prompt data is minimized.
- [ ] Provider retention and training policies are configurable.
- [ ] Usage and cost are recorded.

## Tool security

- [ ] All tool operations pass through Tool Execution Gateway.
- [ ] Authorization precedes execution.
- [ ] Exact tool version and resource are validated.
- [ ] Approval is bound to the requested action.
- [ ] Adapter destinations are trusted configuration.
- [ ] Provider credentials are scoped.
- [ ] Output is validated and bounded.

## Data security

- [ ] Tenant isolation is tested at application and database layers.
- [ ] Sensitive data is encrypted in transit and at rest.
- [ ] Cache and object storage are tenant-scoped.
- [ ] Retention and deletion policies are defined.
- [ ] Logs and traces are redacted.

## Operations

- [ ] Network boundaries are implemented.
- [ ] Secrets rotation is supported.
- [ ] Security events are auditable.
- [ ] Dependency and container scanning are enabled.
- [ ] Backup and recovery procedures are tested.
- [ ] Incident response procedures are documented.

# 17. Architecture decisions

| ID | Decision |
|---|---|
| DF-001 | Adopt explicit logical trust zones. |
| DF-002 | Treat all user and external content as untrusted. |
| DF-003 | Enforce tenant isolation at application and persistence layers. |
| DF-004 | Centralize model access through LLM Gateway. |
| DF-005 | Centralize tool execution through Tool Execution Gateway. |
| DF-006 | Keep credentials outside agent definitions and execution prompts. |
| DF-007 | Use reference-based credential resolution. |
| DF-008 | Classify data before external transmission. |
| DF-009 | Apply data minimization to model and integration requests. |
| DF-010 | Require independent authorization for sensitive actions. |
| DF-011 | Treat tool and model outputs as untrusted. |
| DF-012 | Record security-sensitive events in protected audit storage. |
| DF-013 | Propagate correlation and execution identifiers across boundaries. |
| DF-014 | Apply network segmentation and restricted egress. |
| DF-015 | Define data retention and deletion across all storage systems. |

# 18. Final architectural position

Foundry must not rely on agent instructions, model behavior, or provider trust as its primary security mechanism.

The platform's security model is based on independent, deterministic enforcement at every critical boundary:

- Identity establishes who is acting.
- Authorization establishes what the actor may do.
- Governance establishes when human approval is required.
- LLM Gateway controls what information reaches models.
- Tool Execution Gateway controls which external actions can occur.
- Credential Resolver controls access to secrets.
- Data-layer controls enforce tenant isolation.
- Audit infrastructure preserves evidence of sensitive operations.

**The agent can propose an action. The platform decides whether that action is permitted. The gateway controls its execution.**

This separation is a foundational requirement for operating Foundry safely in enterprise environments.
