# Foundry — Use Case Diagram and Functional Scope

**Document ID:** ARC-UC-001  
**Architecture level:** Business and Functional Architecture  
**Status:** Architecture baseline  
**Scope:** Actors, use cases, system boundaries, and functional responsibilities

---

# 1. Purpose

This document establishes the functional scope of Foundry using UML use case modeling.

It identifies:

- System actors and their responsibilities.
- Primary and supporting users.
- External systems interacting with Foundry.
- Business goals supported by the platform.
- Functional use cases.
- Relationships between use cases.
- System boundaries.
- Main actor-to-capability mappings.
- Functional scope and exclusions.

The document is intended for product owners, enterprise architects, engineering teams, security teams, and client stakeholders.

# 2. System overview

Foundry is an enterprise Agent Execution Platform that enables organizations to define, manage, execute, orchestrate, govern, and monitor AI agents.

The platform supports agent-driven business and technical activities through controlled access to:

- Large Language Models.
- Enterprise applications.
- Databases.
- Software repositories.
- Internal APIs.
- MCP-enabled tools.
- Enterprise workflows.

Foundry provides centralized execution, security, governance, observability, and cost management.

## 2.1 Business objectives

| ID | Business objective |
|---|---|
| BO-01 | Accelerate delivery of AI-powered business solutions. |
| BO-02 | Standardize agent development and execution. |
| BO-03 | Reuse agent capabilities across projects and departments. |
| BO-04 | Integrate agents securely with enterprise systems. |
| BO-05 | Control agent permissions and execution risks. |
| BO-06 | Provide visibility into agent execution and outcomes. |
| BO-07 | Control model consumption and operational costs. |
| BO-08 | Support enterprise-scale agent operations. |
| BO-09 | Enable human supervision and approval of sensitive actions. |
| BO-10 | Preserve traceability and accountability. |

# 3. System boundary

The Foundry system boundary includes:

- Web application and APIs.
- Identity and access management integration.
- Agent management.
- Agent execution and orchestration.
- LLM Gateway.
- Tool Registry and Tool Execution Gateway.
- Enterprise Integration Layer.
- Approval and governance.
- Observability and audit.
- Usage and cost management.
- Administrative capabilities.

External systems remain outside the Foundry boundary, even when Foundry integrates with them.

# 4. Actors

Actors represent people, organizations, or external systems that interact with Foundry.

## 4.1 Primary human actors

### A1 — Platform Administrator

Responsible for operating and configuring the Foundry platform.

Goals:

- Manage tenants.
- Manage platform configuration.
- Configure platform-level integrations.
- Manage platform administrators.
- Monitor system health.
- Review platform-wide operational metrics.
- Manage global policies.

### A2 — Tenant Administrator

Responsible for configuring Foundry within an organization.

Goals:

- Manage tenant users.
- Assign roles and permissions.
- Configure tenant integrations.
- Manage tenant-level agent access.
- Define tenant execution policies.
- Monitor tenant consumption.
- Review tenant audit records.

### A3 — Agent Developer

Responsible for defining and maintaining agents.

Goals:

- Create agent definitions.
- Configure agent capabilities.
- Define instructions and input/output schemas.
- Select approved models.
- Declare required tools.
- Test agents.
- Publish agent versions.
- Manage agent lifecycle.

### A4 — Agent Operator

Responsible for executing and monitoring agents.

Goals:

- Discover available agents.
- Start executions.
- Provide execution inputs.
- Monitor execution status.
- Inspect execution results.
- Cancel eligible executions.
- Investigate failures.

### A5 — Business User

Uses approved agents to perform business activities.

Goals:

- Select an appropriate agent.
- Submit a business request.
- Provide required information.
- Receive execution results.
- Review generated artifacts.
- Track request status.

### A6 — Security Administrator

Responsible for security governance.

Goals:

- Define access policies.
- Review permissions.
- Configure security guardrails.
- Investigate suspicious operations.
- Review security audit records.
- Manage risk classifications.
- Monitor policy violations.

### A7 — Approver

Responsible for approving or rejecting sensitive operations.

Goals:

- Review pending approval requests.
- Understand the requested action.
- Inspect relevant context.
- Approve or reject the operation.
- Provide a justification.
- Review the outcome.

### A8 — FinOps Administrator

Responsible for managing platform consumption and costs.

Goals:

- Monitor model usage.
- Monitor agent execution costs.
- Configure quotas and budgets.
- Identify expensive agents.
- Review provider consumption.
- Generate cost reports.

### A9 — Auditor / Compliance Officer

Responsible for reviewing platform activities and compliance evidence.

Goals:

- Review audit records.
- Trace agent executions.
- Inspect approval history.
- Verify access control enforcement.
- Review policy compliance.
- Export authorized audit evidence.

## 4.2 External system actors

### E1 — Enterprise Identity Provider

Examples:

- Microsoft Entra ID.
- Okta.
- Other OIDC-compatible identity providers.

Responsibilities:

- Authenticate users.
- Issue identity tokens.
- Support enterprise identity federation.

### E2 — LLM Provider

Examples:

- OpenAI.
- Azure OpenAI.
- Anthropic.
- Other approved model providers.

Responsibilities:

- Process model requests.
- Return model responses.
- Provide provider usage information where available.

### E3 — Enterprise Application

Examples:

- ServiceNow.
- Salesforce.
- Jira.
- Microsoft 365.
- SAP.

Responsibilities:

- Expose approved business capabilities.
- Accept authorized operations.
- Return business data and operation results.

### E4 — Source Code Platform

Examples:

- GitHub.
- GitLab.

Responsibilities:

- Provide repository information.
- Support approved source-code operations.
- Support issues, branches, commits, and pull requests.

### E5 — Database System

Responsibilities:

- Provide authorized data access.
- Execute approved database operations.
- Enforce database-level security policies.

### E6 — MCP Server

Responsibilities:

- Expose approved MCP tools.
- Process tool requests.
- Return structured results.

### E7 — Internal Enterprise Service

Responsibilities:

- Expose internal platform capabilities.
- Process approved service requests.
- Return normalized responses.

# 5. High-level UML Use Case Diagram

```mermaid id="k0sp8w"
flowchart TB
    subgraph ACTORS["Human and External Actors"]
        PA["Platform Administrator"]
        TA["Tenant Administrator"]
        AD["Agent Developer"]
        AO["Agent Operator"]
        BU["Business User"]
        SA["Security Administrator"]
        AP["Approver"]
        FA["FinOps Administrator"]
        AU["Auditor"]
        IDP["Identity Provider"]
        LLM["LLM Provider"]
        EXT["Enterprise Systems"]
    end

    subgraph FOUNDRY["Foundry — Agent Execution Platform"]
        UC1(["Manage Tenants and Users"])
        UC2(["Manage Roles and Policies"])
        UC3(["Configure Integrations"])
        UC4(["Create and Manage Agents"])
        UC5(["Test and Publish Agents"])
        UC6(["Discover Available Agents"])
        UC7(["Execute Agents"])
        UC8(["Monitor Executions"])
        UC9(["Review Execution Results"])
        UC10(["Approve Sensitive Actions"])
        UC11(["Manage Tool Permissions"])
        UC12(["Monitor Platform Operations"])
        UC13(["Manage Usage and Costs"])
        UC14(["Review Audit Records"])
        UC15(["Manage Model Access"])
        UC16(["Execute Controlled Tool Operations"])
    end

    PA --- UC1
    PA --- UC12
    TA --- UC1
    TA --- UC2
    TA --- UC3
    TA --- UC11

    AD --- UC4
    AD --- UC5
    AD --- UC15

    AO --- UC6
    AO --- UC7
    AO --- UC8
    AO --- UC9

    BU --- UC6
    BU --- UC7
    BU --- UC9

    SA --- UC2
    SA --- UC11
    SA --- UC14

    AP --- UC10

    FA --- UC13
    AU --- UC14

    IDP --- UC1
    LLM --- UC15
    EXT --- UC3
    EXT --- UC16
```

The diagram provides a high-level stakeholder view. Detailed relationships and business rules are defined in the following sections.

# 6. Functional use case catalog

## 6.1 Platform administration

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-001 | Manage platform configuration | Platform Administrator | Configure global settings |
| UC-002 | Manage tenants | Platform Administrator | Create and manage organizations |
| UC-003 | Manage platform administrators | Platform Administrator | Control platform administration |
| UC-004 | Monitor platform health | Platform Administrator | Monitor operational status |
| UC-005 | Configure global integrations | Platform Administrator | Manage platform integration settings |

## 6.2 Identity and access management

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-010 | Authenticate user | User | Access the platform |
| UC-011 | Manage tenant users | Tenant Administrator | Manage organization members |
| UC-012 | Assign roles | Tenant Administrator | Grant authorized responsibilities |
| UC-013 | Define access policies | Security Administrator | Control resource access |
| UC-014 | Manage service identities | Tenant Administrator | Configure trusted service access |
| UC-015 | Review access permissions | Security Administrator | Verify effective permissions |

## 6.3 Agent management

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-020 | Create agent | Agent Developer | Define a new agent |
| UC-021 | Configure agent instructions | Agent Developer | Define agent behavior |
| UC-022 | Define agent input/output schemas | Agent Developer | Standardize agent contracts |
| UC-023 | Declare agent capabilities | Agent Developer | Specify required capabilities |
| UC-024 | Configure model selection | Agent Developer | Select an approved model |
| UC-025 | Declare tool requirements | Agent Developer | Specify required tools |
| UC-026 | Test agent | Agent Developer | Validate behavior |
| UC-027 | Publish agent version | Agent Developer | Make a version available |
| UC-028 | Deprecate agent version | Agent Developer | Retire an obsolete version |
| UC-029 | Discover available agents | Agent Operator | Find an approved agent |

## 6.4 Agent execution and orchestration

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-030 | Start agent execution | Agent Operator | Execute an agent |
| UC-031 | Submit execution input | Business User | Provide task information |
| UC-032 | Monitor execution | Agent Operator | Track execution progress |
| UC-033 | Inspect execution events | Agent Operator | Understand execution activity |
| UC-034 | Cancel execution | Agent Operator | Stop an eligible execution |
| UC-035 | Retry failed execution | Agent Operator | Recover from execution failure |
| UC-036 | Retrieve execution results | Business User | Access final results |
| UC-037 | Manage execution artifacts | Agent Operator | Access generated documents and files |

## 6.5 Tool and enterprise integration

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-040 | Register tool definition | Tenant Administrator | Register an approved capability |
| UC-041 | Configure tool integration | Tenant Administrator | Configure provider connection |
| UC-042 | Assign tool permissions | Security Administrator | Control tool access |
| UC-043 | Execute tool operation | Agent Runtime | Invoke an authorized tool |
| UC-044 | Discover MCP tools | Tenant Administrator | Inspect available MCP capabilities |
| UC-045 | Approve tool activation | Security Administrator | Authorize tool availability |
| UC-046 | Monitor integration health | Tenant Administrator | Verify connectivity |
| UC-047 | Revoke integration credentials | Tenant Administrator | Remove integration access |

## 6.6 Governance and approvals

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-050 | Request approval | Agent Runtime | Request authorization for a sensitive action |
| UC-051 | Review approval request | Approver | Inspect a pending action |
| UC-052 | Approve operation | Approver | Authorize an operation |
| UC-053 | Reject operation | Approver | Refuse an operation |
| UC-054 | Review policy violations | Security Administrator | Investigate denied actions |
| UC-055 | Manage execution guardrails | Security Administrator | Define operational restrictions |

## 6.7 Model and usage management

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-060 | Configure model provider | Tenant Administrator | Configure approved model access |
| UC-061 | Manage model aliases | Platform Administrator | Manage logical model identifiers |
| UC-062 | Define model policies | Security Administrator | Control model usage |
| UC-063 | Monitor model consumption | FinOps Administrator | Track token usage |
| UC-064 | Manage budgets and quotas | FinOps Administrator | Control consumption |
| UC-065 | Generate cost reports | FinOps Administrator | Analyze operational cost |

## 6.8 Audit and compliance

| ID | Use case | Primary actor | Goal |
|---|---|---|---|
| UC-070 | Search audit events | Auditor | Investigate platform activities |
| UC-071 | Trace agent execution | Auditor | Reconstruct execution history |
| UC-072 | Review approval history | Auditor | Verify approval decisions |
| UC-073 | Export audit evidence | Auditor | Produce compliance evidence |
| UC-074 | Review security events | Security Administrator | Investigate security incidents |

# 7. Detailed use case relationships

Use cases can include other use cases or extend them under specific conditions.

## 7.1 Agent execution relationships

Starting an execution involves several mandatory capabilities:

```mermaid id="v29pkf"
flowchart TB
    START(["UC-030 Start Agent Execution"])
    AUTH(["UC-010 Authenticate User"])
    PERM(["Validate Execution Permission"])
    AGENT(["Resolve Published Agent"])
    INPUT(["UC-031 Validate Execution Input"])
    MODEL(["Validate Model Policy"])
    CREATE(["Create Execution Record"])
    QUEUE(["Dispatch Execution"])
    MONITOR(["UC-032 Monitor Execution"])

    START --> AUTH
    START --> PERM
    START --> AGENT
    START --> INPUT
    START --> MODEL
    START --> CREATE
    CREATE --> QUEUE
    QUEUE --> MONITOR
```

The execution permission and policy checks are mandatory preconditions, not optional capabilities.

## 7.2 Tool execution and approval

```mermaid id="n0dkcf"
flowchart TB
    TOOL(["UC-043 Execute Tool Operation"])
    VALIDATE(["Validate Tool Definition and Input"])
    AUTH(["Authorize Tool Operation"])
    APPROVAL(["UC-050 Request Approval"])
    REVIEW(["UC-051 Review Approval Request"])
    DECISION(["UC-052 / UC-053 Approve or Reject"])
    EXECUTE(["Execute Approved Operation"])
    AUDIT(["Record Audit Outcome"])

    TOOL --> VALIDATE
    VALIDATE --> AUTH
    AUTH -->|Approval required| APPROVAL
    APPROVAL --> REVIEW
    REVIEW --> DECISION
    DECISION -->|Approved| EXECUTE
    DECISION -->|Rejected| AUDIT
    AUTH -->|Allowed| EXECUTE
    AUTH -->|Denied| AUDIT
    EXECUTE --> AUDIT
```

Approval is required only when the applicable policy demands it. It is not a substitute for normal authorization.

## 7.3 Agent publication

```mermaid id="l7ek9s"
flowchart TB
    CREATE(["UC-020 Create Agent"])
    CONFIG(["Configure Agent"])
    SCHEMA(["Define Input and Output Schemas"])
    CAP(["Declare Capabilities"])
    VALIDATE(["Validate Definition"])
    TEST(["UC-026 Test Agent"])
    REVIEW(["Review Agent"])
    PUBLISH(["UC-027 Publish Version"])

    CREATE --> CONFIG
    CONFIG --> SCHEMA
    SCHEMA --> CAP
    CAP --> VALIDATE
    VALIDATE --> TEST
    TEST --> REVIEW
    REVIEW --> PUBLISH
```

Publishing an agent makes its version available according to platform policy. It does not automatically grant access to tools, models, or enterprise resources.

# 8. Actor-to-capability matrix

| Capability | Platform Admin | Tenant Admin | Developer | Operator | Business User | Security Admin | Approver | FinOps | Auditor |
|---|---|---|---|---|---|---|---|---|---|
| Tenant management | Full | Own tenant | — | — | — | Review | — | — | Review |
| User management | Platform | Own tenant | — | — | — | Review | — | — | Review |
| Agent definition | Oversight | Configure access | Full | View | View | Review | — | — | Review |
| Agent publication | Oversight | Policy-dependent | Authorized | — | — | Review | — | — | Review |
| Agent execution | Oversight | Configure access | Test | Full | Authorized | Review | — | — | Review |
| Tool configuration | Global | Tenant | Declare needs | — | — | Review | — | — | Review |
| Tool authorization | Global policy | Tenant policy | — | — | — | Full | — | — | Review |
| Approval decisions | — | Optional | — | — | — | Optional | Full | — | Review |
| Cost management | Global | Tenant | Own usage view | Own execution | Own usage view | Review | — | Full | Review |
| Audit access | Platform | Tenant scope | Limited | Limited | Limited | Security scope | Own decisions | Cost scope | Authorized scope |

Actual permissions must be derived from configured roles and policies. This table describes intended responsibilities, not an authorization implementation.

# 9. Main actor workflows

## 9.1 Business user workflow

1. Authenticate using enterprise identity.
2. Access the Foundry workspace.
3. Discover available agents.
4. Select an authorized agent.
5. Submit task information.
6. Monitor execution progress.
7. Review the result.
8. Download or access generated artifacts.

Expected outcome: business task completed with traceable execution.

## 9.2 Agent developer workflow

1. Create an agent definition.
2. Define instructions.
3. Configure input and output schemas.
4. Declare model requirements.
5. Declare tool requirements.
6. Validate the definition.
7. Test the agent.
8. Publish a new version.
9. Monitor agent quality and usage.

Expected outcome: a validated and published agent version.

## 9.3 Tenant administrator workflow

1. Configure tenant settings.
2. Invite users.
3. Assign roles.
4. Configure enterprise connections.
5. Register approved integrations.
6. Assign access policies.
7. Monitor tenant operations and consumption.

Expected outcome: a secure tenant environment.

## 9.4 Approver workflow

1. Receive an approval request.
2. Inspect the requesting agent and execution.
3. Review action and resource details.
4. Examine relevant risk information.
5. Approve or reject.
6. Provide a justification.
7. Review the resulting operation status.

Expected outcome: controlled human oversight of sensitive operations.

# 10. Functional scope

## 10.1 In scope

Foundry is responsible for:

- Tenant and user management.
- Agent definition and lifecycle.
- Agent execution.
- Agent orchestration.
- Model access abstraction.
- Tool registration and authorization.
- Enterprise integration management.
- Human approval workflows.
- Audit and execution traceability.
- Usage and cost management.
- Platform administration.
- Security guardrails.
- Operational monitoring.

## 10.2 Outside the platform boundary

The following remain external responsibilities or separate products:

- Enterprise identity provider implementation.
- LLM model training and hosting by external providers.
- Source-code repository hosting.
- Enterprise business application implementation.
- Customer database administration.
- External MCP server implementation.
- Enterprise network ownership.
- Customer business process ownership.
- Enterprise regulatory interpretation and legal decisions.

Foundry can integrate with these systems and enforce platform-level controls, but it does not replace their underlying responsibilities.

# 11. Stakeholder questions and discovery requirements

The following questions should be answered during client discovery.

## Organization and tenancy

- Does each business unit require a separate tenant?
- Will multiple legal entities share a tenant?
- Who owns tenant administration?
- Are users allowed to belong to multiple tenants?

## Agent development

- Who can create agents?
- Is agent publication subject to review?
- Can agents be shared across departments?
- Are agents centrally managed or business-unit managed?
- Who owns agent quality and lifecycle?

## Execution

- Can business users execute agents directly?
- Are executions synchronous, asynchronous, or both?
- Are long-running workflows required?
- Can users cancel or retry executions?
- Are execution results subject to retention policies?

## Enterprise integration

- Which systems must be integrated?
- Which operations are read-only?
- Which operations can modify enterprise data?
- Who owns integration credentials?
- Are MCP servers already available?
- Are there network restrictions or private endpoints?

## Governance

- Which actions require approval?
- Who can approve?
- Is dual approval required for critical operations?
- What is the approval expiration policy?
- What audit evidence is mandatory?

## FinOps

- Are budgets managed globally or by tenant?
- Are quotas required per user, agent, or execution?
- How should costs be allocated?
- Are different model providers subject to different policies?

# 12. Functional requirements derived from use cases

| Requirement ID | Requirement | Related use cases |
|---|---|---|
| FR-001 | The platform shall authenticate users through configured enterprise identity providers. | UC-010 |
| FR-002 | The platform shall enforce tenant-scoped access control. | UC-011–015 |
| FR-003 | Authorized developers shall be able to create and version agent definitions. | UC-020–028 |
| FR-004 | The platform shall validate agent input and output contracts. | UC-022, UC-026 |
| FR-005 | Authorized users shall be able to execute approved agents. | UC-029–036 |
| FR-006 | The platform shall support asynchronous execution and monitoring. | UC-030–037 |
| FR-007 | Agent model access shall pass through the LLM Gateway. | UC-024, UC-060–062 |
| FR-008 | Tool operations shall pass through the Tool Execution Gateway. | UC-040–047 |
| FR-009 | Tool permissions shall be independent of agent declarations. | UC-023, UC-042 |
| FR-010 | Sensitive actions shall support human approval. | UC-050–053 |
| FR-011 | The platform shall maintain audit records for security-sensitive operations. | UC-070–074 |
| FR-012 | The platform shall measure model and agent consumption. | UC-063–065 |
| FR-013 | The platform shall support tenant and platform-level administration. | UC-001–005 |
| FR-014 | The platform shall support operational health monitoring. | UC-004, UC-046 |
| FR-015 | The platform shall support integration credential revocation. | UC-047 |

# 13. Non-functional requirements

Use cases also imply the following non-functional requirements.

| ID | Requirement |
|---|---|
| NFR-001 | Tenant data must be isolated. |
| NFR-002 | All sensitive operations must be authorized. |
| NFR-003 | Long-running executions must not depend on an open browser connection. |
| NFR-004 | Execution operations must support reliable retries and idempotency. |
| NFR-005 | Platform interactions must be observable and traceable. |
| NFR-006 | The platform must support configurable resource quotas. |
| NFR-007 | External integrations must use securely managed credentials. |
| NFR-008 | The platform must support horizontal scaling of execution workers. |
| NFR-009 | External provider failures must not compromise platform state integrity. |
| NFR-010 | Sensitive data must be protected throughout its lifecycle. |

# 14. MVP prioritization

A practical initial release should prioritize the capabilities necessary to deliver a complete, secure agent execution lifecycle.

| Priority | Functional scope | Use cases |
|---|---|---|
| P0 | Authentication and tenant context | UC-010–012 |
| P0 | Agent definition and lifecycle | UC-020–029 |
| P0 | Agent execution | UC-030–037 |
| P0 | LLM Gateway | UC-024, UC-060 |
| P0 | Tool Registry and Gateway | UC-040–043 |
| P0 | Basic authorization | UC-013, UC-042 |
| P0 | Execution monitoring | UC-032–033 |
| P0 | Audit trail | UC-070–072 |
| P1 | Human approvals | UC-050–053 |
| P1 | Enterprise integrations | UC-041–047 |
| P1 | Usage and cost reporting | UC-063–065 |
| P1 | Advanced governance | UC-054–055 |
| P2 | Advanced evaluation | Future evaluation capabilities |
| P2 | Advanced workflow orchestration | Workflow capabilities |
| P2 | Advanced FinOps | UC-064–065 |
| P2 | Compliance reporting automation | UC-073–074 |

The priority classification is a proposed product baseline and must be confirmed with stakeholders.

# 15. Acceptance criteria

- [ ] Primary human actors are identified.
- [ ] External system actors are identified.
- [ ] System boundary is explicit.
- [ ] Major business goals are documented.
- [ ] Functional use cases have unique identifiers.
- [ ] Actor-to-capability relationships are documented.
- [ ] Critical use case relationships are represented.
- [ ] Functional scope and exclusions are clear.
- [ ] Stakeholder discovery questions are documented.
- [ ] Functional requirements are traceable to use cases.
- [ ] Non-functional requirements are identified.
- [ ] MVP priorities are proposed and ready for stakeholder validation.

# 16. Final architectural position

Foundry serves several stakeholder groups, each with different responsibilities and access requirements.

The business user consumes agent capabilities. The developer defines and publishes them. The operator manages execution. Administrators configure the platform and tenant environments. Security administrators enforce governance. Approvers supervise sensitive actions. Auditors verify accountability.

External systems provide identity, models, tools, and enterprise data.

The platform connects these actors through controlled interfaces and governed execution workflows.

**Foundry's primary business capability is not simply running AI agents. It is enabling organizations to operate agents as governed, reusable, observable, and secure enterprise capabilities.**
