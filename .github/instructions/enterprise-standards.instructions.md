---
description: Shared enterprise engineering, security, and governance standards for all Python agents.
applyTo: "**/*.py"
---

# Enterprise Engineering Standards

## 1. General Principles

- Prefer simple, maintainable, and modular solutions.
- Follow existing repository conventions.
- Avoid unnecessary complexity and dependencies.
- Explain important architectural decisions.

## 2. Python Standards

- Use Python 3.12.
- Use type hints where appropriate.
- Write small, focused functions.
- Separate business logic from infrastructure concerns.
- Use meaningful names for variables, functions, and classes.
- Handle exceptions explicitly.
- Avoid duplicated logic.

## 3. Security Standards

- Never hardcode credentials, passwords, or API keys.
- Never expose secrets in logs or error messages.
- Validate untrusted input.
- Apply least-privilege principles.
- Protect sensitive information.
- Do not introduce insecure defaults.

## 4. Testing Standards

- Include tests for business-critical functionality.
- Prefer automated tests.
- Consider edge cases and failure scenarios.
- Do not claim tests passed unless they were actually executed.
- Do not invent test results.

## 5. Enterprise Governance

- Follow the relevant client-specific rules in the knowledge directory.
- Identify conflicts between technical recommendations and client requirements.
- Do not invent organizational policies.
- Ask for clarification when requirements are ambiguous.
- Recommend human review for unresolved security or governance decisions.

## 6. Agent Behaviour

- Inspect relevant files before making recommendations.
- Explain findings using evidence from the repository.
- Distinguish facts from assumptions.
- Prefer incremental changes.
- Do not modify files unless explicitly requested.
- Do not introduce new dependencies without approval.

## 7. Client-Specific Knowledge

Before making client-related recommendations, review the applicable client knowledge document.

For Client Alpha, use:

`knowledge/clients/client-alpha-rules.md`

Do not assume Client Alpha rules apply to other clients.
