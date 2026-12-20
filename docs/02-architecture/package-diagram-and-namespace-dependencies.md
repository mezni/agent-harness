# Foundry — Package Diagram and Namespace Dependency Architecture

**Document ID:** ARC-PKG-001  
**Architecture level:** Software Architecture  
**Status:** Architecture baseline  
**Scope:** Monorepo, backend packages, frontend namespaces, and dependency mapping  
**Related documents:**
- Component Architecture and Module Wiring
- Interface Catalog
- Data Flow and Trust Boundary Architecture

---

# 1. Purpose

This document establishes the package and namespace architecture for Foundry.

It defines:

- Repository-level organization.
- Backend Python package structure.
- Frontend TypeScript namespace structure.
- Domain ownership.
- Application and infrastructure boundaries.
- Package dependency direction.
- Cross-domain communication rules.
- Shared contract placement.
- Testing organization.
- Import and dependency governance.

The structure must support a large enterprise platform without becoming a monolithic package or a collection of tightly coupled micro-packages.

# 2. Architecture principles

| Principle | Requirement |
|---|---|
| Domain ownership | Every business capability has a clearly owned domain package. |
| Layered architecture | Domain, application, and infrastructure responsibilities are separated. |
| Dependency inversion | Inner layers do not depend on outer layers. |
| Framework independence | Domain packages do not depend on FastAPI or agent frameworks. |
| Explicit integration | Cross-domain communication uses application interfaces or contracts. |
| No circular dependencies | Package dependency graphs must remain acyclic. |
| Cohesion | Related functionality belongs together. |
| Replaceability | Infrastructure implementations can be replaced without rewriting domain logic. |
| Testability | Each package can be tested independently. |
| Controlled shared code | Shared packages contain only genuinely reusable abstractions. |

# 3. Monorepo structure

Recommended repository organization:

```text
foundry/
│
├── backend/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── src/
│   │   └── agent_harness/
│   │       ├── api/
│   │       ├── application/
│   │       ├── domains/
│   │       ├── infrastructure/
│   │       ├── integrations/
│   │       ├── workers/
│   │       └── core/
│   │
│   └── tests/
│
├── frontend/
│   ├── package.json
│   ├── pnpm-lock.yaml
│   ├── public/
│   └── src/
│       ├── app/
│       ├── features/
│       ├── components/
│       ├── hooks/
│       ├── services/
│       ├── stores/
│       ├── types/
│       └── lib/
│
├── database/
│   ├── migrations/
│   ├── seeds/
│   └── schemas/
│
├── infrastructure/
│   ├── docker/
│   ├── terraform/
│   ├── kubernetes/
│   └── scripts/
│
├── docs/
│   ├── 01-product/
│   ├── 02-architecture/
│   ├── 03-security/
│   ├── 04-development/
│   ├── 05-operations/
│   ├── 06-enterprise-integration/
│   └── presentations/
│
├── scripts/
├── tests/
│   ├── integration/
│   ├── e2e/
│   ├── performance/
│   └── security/
│
├── .github/
│   └── workflows/
│
├── docker-compose.yml
├── Makefile
├── .env.example
├── .gitignore
├── .editorconfig
├── .dockerignore
├── README.md
└── CHANGELOG.md
```

The backend package remains `agent_harness` for compatibility with the existing implementation. Foundry is the product and repository name.

# 4. Backend package architecture

## 4.1 Top-level package responsibilities

| Package | Responsibility |
|---|---|
| `api` | HTTP transport and request/response handling |
| `application` | Use cases and orchestration |
| `domains` | Business concepts, rules, and contracts |
| `infrastructure` | Technical implementations |
| `integrations` | External provider adapters and connectors |
| `workers` | Asynchronous execution entry points |
| `core` | Minimal cross-cutting primitives and configuration |

## 4.2 Recommended backend structure

```text
backend/src/agent_harness/
│
├── __init__.py
│
├── api/
│   ├── __init__.py
│   ├── dependencies/
│   ├── middleware/
│   ├── exceptions/
│   └── v1/
│       ├── __init__.py
│       ├── router.py
│       ├── health.py
│       ├── projects.py
│       ├── agents.py
│       ├── executions.py
│       ├── tools.py
│       ├── approvals.py
│       └── audit.py
│
├── application/
│   ├── __init__.py
│   ├── commands/
│   ├── queries/
│   ├── services/
│   ├── workflows/
│   ├── ports/
│   └── dto/
│
├── domains/
│   ├── __init__.py
│   │
│   ├── identity/
│   ├── authorization/
│   ├── tenants/
│   ├── users/
│   ├── projects/
│   ├── agents/
│   ├── executions/
│   ├── tools/
│   ├── models/
│   ├── approvals/
│   ├── audit/
│   ├── workflows/
│   ├── documents/
│   ├── evaluations/
│   └── usage/
│
├── infrastructure/
│   ├── __init__.py
│   │
│   ├── database/
│   │   ├── session.py
│   │   ├── base.py
│   │   └── repositories/
│   │
│   ├── cache/
│   ├── messaging/
│   ├── storage/
│   ├── security/
│   ├── observability/
│   └── secrets/
│
├── integrations/
│   ├── __init__.py
│   ├── llm/
│   ├── github/
│   ├── gitlab/
│   ├── mcp/
│   ├── databases/
│   ├── enterprise/
│   └── internal_services/
│
├── workers/
│   ├── __init__.py
│   ├── execution/
│   ├── workflows/
│   ├── scheduled/
│   └── maintenance/
│
└── core/
    ├── __init__.py
    ├── config.py
    ├── logging.py
    ├── exceptions.py
    ├── types.py
    ├── constants.py
    └── contracts/
```

This is the target organization. Existing modules should be moved incrementally, with imports and tests updated together.

# 5. Domain package organization

Each domain should own its business rules and expose a deliberate public interface.

Recommended internal structure:

```text
domains/
└── tools/
    ├── __init__.py
    │
    ├── models.py
    ├── enums.py
    ├── exceptions.py
    ├── policies.py
    ├── contracts.py
    │
    ├── services/
    │   ├── __init__.py
    │   ├── catalog.py
    │   ├── authorization.py
    │   └── execution.py
    │
    ├── repositories/
    │   └── contracts.py
    │
    └── adapters/
        ├── __init__.py
        ├── base.py
        ├── registry.py
        ├── http/
        ├── mcp/
        ├── database/
        ├── github/
        └── gitlab/
```

The exact existing BUILD-12 structure may differ. Do not move existing adapters merely to match this diagram if doing so would create unnecessary migration risk.

## 5.1 Domain ownership

| Domain | Owns |
|---|---|
| Identity | Authentication identity and identity lifecycle |
| Authorization | Access decisions and permission policies |
| Tenants | Tenant lifecycle and tenant configuration |
| Users | User profiles and membership |
| Projects | Project lifecycle and project metadata |
| Agents | Agent definitions, versions, and lifecycle |
| Executions | Execution state, lifecycle, and results |
| Tools | Tool definitions, registry, and execution contracts |
| Models | Model aliases, policies, and usage contracts |
| Approvals | Approval requests and decisions |
| Audit | Audit events and audit queries |
| Workflows | Workflow definitions and lifecycle |
| Documents | Documents and artifacts |
| Evaluations | Agent and model evaluation |
| Usage | Consumption and cost records |

A domain must not own another domain's database tables or internal business rules.

# 6. Dependency architecture

## 6.1 Logical dependency direction

```mermaid
flowchart TB
    API["API Layer"]
    APP["Application Layer"]
    DOMAIN["Domain Layer"]
    PORTS["Ports / Contracts"]
    INFRA["Infrastructure Implementations"]
    INT["External Integrations"]
    WORKERS["Worker Entrypoints"]

    API --> APP
    WORKERS --> APP
    APP --> DOMAIN
    APP --> PORTS
    INFRA --> PORTS
    INT --> PORTS

    style DOMAIN fill:#d1fae5,stroke:#047857
    style PORTS fill:#dbeafe,stroke:#1d4ed8
```

Interpretation:

- API and workers invoke application use cases.
- Application coordinates domain behavior.
- Application depends on contracts.
- Infrastructure and integration implementations satisfy those contracts.
- Domain packages remain independent of technical implementation details.

The composition root wires concrete implementations to the contracts.

## 6.2 Allowed dependencies

| From | May depend on |
|---|---|
| API | Application, API schemas, core |
| Application | Domain, application ports, core |
| Domain | Domain, minimal core primitives |
| Infrastructure | Application ports, domain contracts, core |
| Integrations | Explicit integration ports, domain contracts, core |
| Workers | Application, infrastructure composition |
| Core | Python standard library and carefully selected foundational abstractions |

## 6.3 Forbidden dependencies

The following dependencies are prohibited:

- Domain → FastAPI.
- Domain → SQLAlchemy.
- Domain → Redis client.
- Domain → RabbitMQ client.
- Domain → LangGraph.
- Domain → OpenAI SDK.
- Domain → GitHub/GitLab SDK.
- Domain → HTTP transport implementations.
- Domain → API request or response schemas.
- Domain → another domain's internal implementation modules.

Infrastructure must not call API route handlers.

API handlers must not directly implement business rules or access database models.

# 7. Domain dependency mapping

Some domains need to collaborate. The following mapping defines permitted logical relationships.

```mermaid
flowchart TB
    ID["Identity"]
    AUTH["Authorization"]
    TEN["Tenants"]
    PROJ["Projects"]
    AG["Agents"]
    EX["Executions"]
    TOOL["Tools"]
    MODEL["Models"]
    APPROVAL["Approvals"]
    AUDIT["Audit"]
    WF["Workflows"]
    DOC["Documents"]
    EVAL["Evaluations"]
    USAGE["Usage"]

    AUTH --> ID
    AUTH --> TEN

    PROJ --> TEN
    AG --> TEN
    EX --> AG
    EX --> TEN

    TOOL --> AUTH
    TOOL --> APPROVAL

    MODEL --> AUTH
    EX --> MODEL
    EX --> TOOL

    WF --> EX
    WF --> APPROVAL

    DOC --> PROJ
    DOC --> EX

    EVAL --> EX
    EVAL --> AG

    USAGE --> EX
    USAGE --> MODEL

    EX --> AUDIT
    TOOL --> AUDIT
    APPROVAL --> AUDIT
```

This is a conceptual collaboration map, not permission to import each other's internal modules.

Prefer application-level orchestration and public contracts.

For example, the execution domain should not directly import the internal implementation of the tool authorization service. It should interact through the Tool Execution Gateway contract.

# 8. Application package organization

The application layer contains use cases rather than domain entities or infrastructure implementations.

Recommended structure:

```text
application/
│
├── commands/
│   ├── projects/
│   ├── agents/
│   ├── executions/
│   └── approvals/
│
├── queries/
│   ├── projects/
│   ├── agents/
│   ├── executions/
│   └── audit/
│
├── services/
│   ├── project_service.py
│   ├── agent_service.py
│   ├── execution_service.py
│   └── approval_service.py
│
├── workflows/
│   ├── agent_execution.py
│   └── tool_approval.py
│
├── ports/
│   ├── repositories.py
│   ├── messaging.py
│   ├── storage.py
│   └── providers.py
│
└── dto/
    ├── projects.py
    ├── agents.py
    ├── executions.py
    └── approvals.py
```

Use cases should:

1. Receive a validated request and trusted identity.
2. Perform authorization.
3. Load domain entities.
4. Execute domain behavior.
5. Coordinate persistence.
6. Publish required events.
7. Return application-level results.

Use cases should not know whether persistence uses PostgreSQL or whether messaging uses RabbitMQ.

# 9. Infrastructure and integration separation

Infrastructure and integrations serve different purposes.

## 9.1 Infrastructure

Infrastructure provides generic technical capabilities:

- Database sessions.
- Repository persistence.
- Redis cache.
- RabbitMQ messaging.
- Object storage.
- Secrets management.
- Telemetry.
- Cryptographic utilities.

## 9.2 Integrations

Integrations communicate with external business or technology systems:

- OpenAI, Azure OpenAI, Anthropic.
- GitHub and GitLab.
- MCP servers.
- ServiceNow.
- Salesforce.
- Jira.
- Customer databases.
- Internal enterprise services.

An integration should implement a defined application or domain port.

It should not introduce direct dependencies from the domain layer to provider SDKs.

# 10. Frontend package architecture

The frontend uses feature-oriented organization.

```text
frontend/src/
│
├── app/
│   ├── router.tsx
│   ├── providers/
│   ├── layouts/
│   ├── navigation/
│   └── configuration/
│
├── features/
│   ├── authentication/
│   ├── dashboard/
│   ├── projects/
│   ├── agents/
│   ├── executions/
│   ├── tools/
│   ├── approvals/
│   ├── workflows/
│   ├── documents/
│   ├── evaluations/
│   ├── usage/
│   └── administration/
│
├── components/
│   ├── ui/
│   ├── common/
│   ├── forms/
│   ├── tables/
│   ├── diagrams/
│   └── feedback/
│
├── services/
│   ├── api-client.ts
│   ├── auth.ts
│   └── error-handler.ts
│
├── stores/
│   ├── auth-store.ts
│   └── ui-store.ts
│
├── hooks/
├── types/
├── lib/
├── assets/
└── main.tsx
```

## 10.1 Feature structure

Each feature owns its components, API functions, hooks, schemas, and local types.

Example:

```text
features/
└── executions/
    ├── api/
    │   ├── executions-api.ts
    │   └── execution-events-api.ts
    │
    ├── components/
    │   ├── execution-list.tsx
    │   ├── execution-details.tsx
    │   ├── execution-status.tsx
    │   └── execution-timeline.tsx
    │
    ├── hooks/
    │   ├── use-executions.ts
    │   └── use-execution.ts
    │
    ├── pages/
    │   ├── executions-page.tsx
    │   └── execution-details-page.tsx
    │
    ├── schemas/
    │   └── execution-schema.ts
    │
    ├── types/
    │   └── execution.ts
    │
    └── index.ts
```

The feature's `index.ts` exports only its intended public interface.

Other features should not import its internal components or implementation files.

## 10.2 Frontend dependency direction

```mermaid
flowchart TB
    APP["App / Router"]
    FEATURES["Feature Modules"]
    COMMON["Shared Components"]
    SERVICES["API Services"]
    STORES["Global Stores"]
    LIB["Shared Libraries"]

    APP --> FEATURES
    FEATURES --> COMMON
    FEATURES --> SERVICES
    FEATURES --> STORES
    FEATURES --> LIB
    COMMON --> LIB
    SERVICES --> LIB
```

Rules:

- Features must not import other features' internal modules.
- Shared components must not depend on business features.
- API client must not contain business-specific UI logic.
- Global stores should hold cross-feature state only.
- Feature-specific state belongs inside the feature.
- Server state should use TanStack Query rather than being duplicated in Zustand.
- Shared types should not become a dumping ground for unrelated feature models.

# 11. Public package interfaces

Each major package should expose a deliberate public API.

Example:

```python
# domains/tools/__init__.py

from agent_harness.domains.tools.contracts import (
    ToolAdapter,
    ToolAdapterRegistry,
    ToolRegistry,
)
from agent_harness.domains.tools.models import (
    ToolDefinition,
    ToolInvocation,
    ToolExecutionResult,
)

__all__ = [
    "ToolAdapter",
    "ToolAdapterRegistry",
    "ToolRegistry",
    "ToolDefinition",
    "ToolInvocation",
    "ToolExecutionResult",
]
```

Consumers should import from the package's public interface rather than reaching into internal implementation files.

Example:

```python
from agent_harness.domains.tools import ToolInvocation
```

Avoid:

```python
from agent_harness.domains.tools.services.internal_registry import (
    SomeInternalRegistryHelper,
)
```

Public exports should be kept small and intentional.

# 12. Dependency injection and composition root

Concrete implementations must be assembled in one controlled location.

Recommended structure:

```text
backend/src/agent_harness/
└── bootstrap/
    ├── __init__.py
    ├── container.py
    ├── application.py
    ├── api.py
    └── workers.py
```

Example:

```python
class ApplicationContainer:
    def __init__(self, settings):
        self.settings = settings

        self.database = create_database(settings.database)
        self.cache = create_cache(settings.redis)
        self.message_broker = create_message_broker(
            settings.rabbitmq
        )

        self.tool_registry = create_tool_registry()
        self.tool_authorization = create_tool_authorization(
            database=self.database
        )

        self.tool_gateway = create_tool_execution_gateway(
            registry=self.tool_registry,
            authorization=self.tool_authorization,
        )
```

This is illustrative. Use the existing application lifecycle and dependency-injection conventions when implementing it.

Rules:

- Domain packages never instantiate infrastructure.
- API routes do not construct provider clients.
- Workers reuse the same composition principles as API services.
- Resource lifecycle belongs to application startup and shutdown.
- Tests can replace implementations with fakes.

# 13. Import governance

## 13.1 Python import rules

Allowed:

```python
from agent_harness.domains.tools import ToolDefinition
from agent_harness.application.services.execution import (
    ExecutionApplicationService,
)
```

Prohibited architectural patterns:

```python
# Domain importing infrastructure
from agent_harness.infrastructure.database.session import Session

# Domain importing web framework
from fastapi import Depends

# Domain importing a concrete agent framework
from langgraph.graph import StateGraph
```

Avoid circular imports and implicit dependency registration through import side effects.

## 13.2 Frontend import rules

Prefer feature public interfaces:

```typescript
import { ExecutionStatus } from "@/features/executions";
```

Avoid:

```typescript
import { ExecutionStatus } from
  "@/features/executions/components/internal/execution-status";
```

Use path aliases consistently.

## 13.3 Architecture enforcement

Recommended tools:

Backend:
- Ruff.
- pytest.
- Import Linter.
- mypy or Pyright where appropriate.

Frontend:
- ESLint.
- TypeScript strict mode.
- Dependency-cruiser or an equivalent dependency graph checker.

CI should fail on prohibited dependency directions.

# 14. Testing package structure

Backend:

```text
backend/tests/
│
├── unit/
│   ├── domains/
│   └── application/
│
├── integration/
│   ├── infrastructure/
│   ├── integrations/
│   └── api/
│
├── contract/
│   ├── tools/
│   ├── llm/
│   ├── messaging/
│   └── repositories/
│
└── architecture/
    ├── test_import_boundaries.py
    └── test_package_dependencies.py
```

Frontend:

```text
frontend/src/
└── features/
    └── executions/
        └── __tests__/
            ├── execution-list.test.tsx
            ├── execution-status.test.tsx
            └── execution-api.test.ts
```

Repository-level tests:

```text
tests/
├── e2e/
├── performance/
└── security/
```

Testing ownership:

| Test type | Responsibility |
|---|---|
| Domain unit tests | Domain owner |
| Application unit tests | Application owner |
| Integration tests | Infrastructure/integration owner |
| Contract tests | Interface owner and consumer |
| Architecture tests | Architecture governance |
| E2E tests | Platform QA |
| Security tests | Security engineering |

# 15. Package dependency governance

Every package must have:

- A clear purpose.
- An explicit owner.
- A public interface.
- Defined allowed dependencies.
- Unit tests.
- Contract tests where applicable.
- No circular dependencies.
- No direct dependency on another package's internal implementation.

New packages should only be introduced when they establish a meaningful ownership or architectural boundary.

Do not create separate packages merely to organize a small number of related files.

# 16. Architecture decisions

| ID | Decision |
|---|---|
| PKG-001 | Maintain a monorepo for platform development. |
| PKG-002 | Preserve the existing `agent_harness` Python package name. |
| PKG-003 | Use domain-oriented backend organization. |
| PKG-004 | Separate API, application, domain, infrastructure, and integrations. |
| PKG-005 | Use feature-oriented frontend organization. |
| PKG-006 | Enforce dependency inversion. |
| PKG-007 | Keep domain packages independent of frameworks and infrastructure SDKs. |
| PKG-008 | Use explicit package public interfaces. |
| PKG-009 | Centralize dependency wiring in the composition root. |
| PKG-010 | Enforce dependency rules in CI. |
| PKG-011 | Avoid premature microservices and excessive package fragmentation. |
| PKG-012 | Keep test structure aligned with production package ownership. |

# 17. Implementation migration strategy

The package architecture should be adopted incrementally.

Recommended sequence:

1. Preserve current package paths and establish the target structure.
2. Identify existing package dependencies.
3. Define public interfaces for existing domains.
4. Introduce dependency rules and architecture tests.
5. Move infrastructure implementations behind contracts.
6. Separate external provider integrations from domain packages.
7. Refactor frontend features into explicit public interfaces.
8. Add CI checks for dependency boundaries.
9. Document approved exceptions and migration debt.

Avoid a large one-time refactoring of the entire repository.

# 18. Acceptance criteria

- [ ] Backend has explicit architectural layers.
- [ ] Domain packages have clear ownership.
- [ ] Frontend uses feature-oriented modules.
- [ ] Cross-domain dependencies are explicit.
- [ ] Infrastructure implements defined contracts.
- [ ] External integrations remain outside domain packages.
- [ ] Composition root owns dependency wiring.
- [ ] Public package APIs are documented.
- [ ] Circular dependencies are prohibited.
- [ ] Import boundaries are tested.
- [ ] CI validates package dependency rules.
- [ ] Existing implementations can migrate incrementally.

---

# 19. Final architectural position

Foundry should be structured as a modular monolith with strong package boundaries.

The monorepo provides development and operational simplicity, while domain ownership, dependency inversion, and explicit contracts provide long-term modularity.

The objective is not to maximize the number of packages or services.

The objective is to ensure that each capability can evolve independently without violating the architectural boundaries of the platform.

**A package should expose what other packages need, hide how it works internally, and depend only on abstractions that belong to its architectural layer.**
