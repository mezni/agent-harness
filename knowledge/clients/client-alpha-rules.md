# Client Alpha — Enterprise Business Rules

## 1. Client Profile

- Client ID: CLIENT-ALPHA
- Client name: Client Alpha
- Industry: Financial Services
- Environment: Enterprise
- Data classification: Confidential

These rules are fictional and intended for demonstration purposes.

## 2. Data Protection Rules

- Client data must not be shared with unauthorized external systems.
- Personally identifiable information (PII) must be protected.
- Credentials, API keys, and secrets must never be hardcoded.
- Sensitive information must not be written to application logs.
- Development and testing must use synthetic client data.

## 3. Security Rules

- All external APIs must require authentication.
- Apply least-privilege access.
- Secrets must be stored in an approved secrets manager.
- Security-sensitive operations must be auditable.
- Validate all untrusted input.

## 4. Python Engineering Standards

- Python 3.12 is the standard runtime.
- Use type hints where they improve clarity.
- Separate business logic from infrastructure and API layers.
- Implement appropriate exception handling.
- Include automated tests for business-critical functionality.
- Avoid unnecessary third-party dependencies.

## 5. Architecture Rules

- Prefer modular and reusable components.
- Avoid duplicated business logic.
- External integrations must use approved interfaces.
- Components should be independently testable.
- New architectural dependencies require review.

## 6. AI Agent Rules

- Agents must follow these client rules when making recommendations.
- Agents must not invent client requirements or policies.
- Agents must identify potential conflicts with these rules.
- Agents must explain the reasoning behind recommendations.
- Agents must ask for clarification when requirements are ambiguous.
- Agents must not claim that compliance or security validation passed unless it was actually performed.

## 7. Rule Conflict Handling

If a technical recommendation conflicts with a client rule:

1. Identify the conflicting rule.
2. Explain the potential impact.
3. Recommend a compliant alternative.
4. Escalate unresolved policy questions for human review.

## 8. Governance

These rules are owned by the Client Alpha governance team.

Changes to these rules require review and approval before adoption by agents.
