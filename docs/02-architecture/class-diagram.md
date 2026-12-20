# Domain Model Architecture

This document provides the class diagram and domain model architecture for the agent harness platform.

## 1. Core Domain Class Diagram

```mermaid
classDiagram
direction TB

class Tenant {
  +UUID id
  +string name
  +string slug
  +TenantStatus status
  +activate()
  +suspend(reason)
}

class User {
  +UUID id
  +string external_subject
  +string email
  +string display_name
  +UserStatus status
  +activate()
  +deactivate()
}

class Membership {
  +UUID id
  +UUID tenant_id
  +UUID user_id
  +MembershipStatus status
  +add_role(role)
  +remove_role(role)
}

class Role {
  +UUID id
  +string name
  +string description
}

class Permission {
  +UUID id
  +string resource
  +string action
  +string effect
  +matches(resource, action)
}

class Project {
  +UUID id
  +UUID tenant_id
  +string name
  +string description
  +ProjectStatus status
  +rename(name)
  +archive()
}

class Agent {
  +UUID id
  +UUID tenant_id
  +UUID project_id
  +string name
  +AgentStatus status
  +create_version(definition)
  +publish(version)
  +deprecate()
}

class AgentVersion {
  +UUID id
  +UUID agent_id
  +SemVer version
  +JSON definition
  +string definition_hash
  +AgentVersionStatus status
  +validate()
  +publish()
  +deprecate()
}

class AgentCapability {
  +UUID id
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
  +ExecutionStatus status
  +JSON input_data
  +JSON output_data
  +start()
  +succeed(output)
  +fail(error)
  +cancel(reason)
}

class ExecutionStep {
  +UUID id
  +int sequence
  +string step_type
  +string status
  +JSON input_summary
  +JSON output_summary
  +start()
  +complete(result)
  +fail(error)
}

class ToolDefinition {
  +UUID id
  +string name
  +SemVer version
  +ToolType tool_type
  +ToolOperationType operation_type
  +ToolRiskLevel risk_level
  +ToolStatus status
  +JSON input_schema
  +JSON output_schema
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
  +SemVer tool_version
  +string resource_identifier
  +JSON arguments
  +validate()
}

class AuthorizationDecision {
  +UUID id
  +AuthorizationEffect effect
  +string policy_id
  +string reason_code
  +datetime evaluated_at
  +is_allowed()
  +requires_approval()
}

class ApprovalRequest {
  +UUID id
  +UUID execution_id
  +UUID invocation_id
  +ApprovalStatus status
  +datetime requested_at
  +datetime expires_at
  +approve(decision)
  +reject(reason)
  +expire()
  +cancel()
}

class ApprovalDecision {
  +UUID id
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
  +string credential_reference
  +IntegrationStatus status
  +activate()
  +disable()
  +test_connection()
}

class ModelProvider {
  +UUID id
  +string name
  +string provider_type
  +activate()
  +disable()
}

class ModelDeployment {
  +UUID id
  +UUID provider_id
  +string model_name
  +string deployment_name
  +string status
}

class UsageRecord {
  +UUID id
  +UUID execution_id
  +string usage_type
  +decimal quantity
  +string unit
  +datetime recorded_at
}

class CostRecord {
  +UUID id
  +UUID usage_record_id
  +decimal amount
  +string currency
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
  +datetime occurred_at
  +record()
}

Tenant "1" --> "0..*" Membership
User "1" --> "0..*" Membership
Membership "0..*" --> "0..*" Role
Role "1" --> "0..*" Permission

Tenant "1" --> "0..*" Project
Project "1" --> "0..*" Agent
Tenant "1" --> "0..*" Agent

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

ModelProvider "1" --> "0..*" ModelDeployment

Execution "1" --> "0..*" UsageRecord
UsageRecord "1" --> "0..*" CostRecord

Tenant "1" --> "0..*" IntegrationConnection
Tenant "1" --> "0..*" AuditEvent
```

## 2. Inheritance and Interface Relationships

```mermaid
classDiagram
direction LR

class Principal {
  <<abstract>>
  +string subject_id
  +UUID tenant_id
  +PrincipalType principal_type
}

class HumanPrincipal
class ServicePrincipal
class AgentPrincipal

Principal <|-- HumanPrincipal
Principal <|-- ServicePrincipal
Principal <|-- AgentPrincipal

class ToolAdapter {
  <<interface>>
  +execute(invocation)
  +health_check()
}

class HTTPToolAdapter
class MCPToolAdapter
class GitHubToolAdapter
class GitLabToolAdapter

ToolAdapter <|-- HTTPToolAdapter
ToolAdapter <|-- MCPToolAdapter
ToolAdapter <|-- GitHubToolAdapter
ToolAdapter <|-- GitLabToolAdapter