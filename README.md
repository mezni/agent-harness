# Agent Harness

A reusable, enterprise-oriented Agent Execution Platform for defining, orchestrating, executing, governing and monitoring AI agents.

## Vision

Agent Harness provides a common execution and governance foundation for AI agents across multiple business domains.

It separates agent definitions, execution, orchestration, enterprise integration, security, observability and evaluation into independently evolving capabilities.

## Core principles

- Configuration-driven agent definitions.
- Code-driven and controlled execution.
- Framework-independent core architecture.
- Secure enterprise integration boundary.
- Asynchronous and horizontally scalable execution.
- Multi-tenant isolation.
- First-class governance and guardrails.
- End-to-end observability and auditability.
- Evaluation and continuous improvement.
- Infrastructure portability.

## Technology stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Python management | uv |
| Frontend | React, TypeScript, Vite |
| Frontend package manager | pnpm |
| UI | Tailwind CSS, shadcn/ui |
| Agent framework | LangGraph (initial adapter) |
| Database | PostgreSQL |
| Cache | Redis |
| Messaging | RabbitMQ locally |
| Object storage | MinIO locally |
| Observability | OpenTelemetry |
| Local infrastructure | Docker Compose |
| Cloud target | Microsoft Azure |

## Repository structure

- `backend/`: API, core, domains, adapters and workers.
- `frontend/`: Platform administration and execution interface.
- `infrastructure/`: Local and cloud infrastructure definitions.
- `database/`: Database migrations and seed data.
- `docs/`: Product, architecture, security and operations documentation.
- `tests/`: Integration, E2E and performance tests.

## Local development

Prerequisites:

- Python 3.12 or newer.
- uv.
- Node.js LTS.
- pnpm.
- Docker Engine and Docker Compose.
- Git.

Backend setup:

```bash
cd backend
uv sync
uv run pytest
```

Frontend setup will be documented when the frontend is initialized.

Copy `.env.example` to `.env` and configure local values as required.

## Architecture direction

The application is designed around ports and adapters.

The core does not directly depend on infrastructure providers or agent frameworks. Infrastructure implementations and framework integrations are isolated behind explicit contracts.

Local development is the first deployment target. Azure infrastructure will be introduced as a subsequent deployment target without making Azure a prerequisite for application development.

## Security

- Never commit secrets.
- Enforce authorization at the server and tool execution boundaries.
- Treat external content as untrusted input.
- Use least-privilege permissions.
- Keep human approval for designated high-risk actions.
- Preserve tenant isolation.

## Project status

Initial repository foundation — in progress.
