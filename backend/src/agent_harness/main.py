from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_harness.api.v1.router import api_router
from agent_harness.application.agents.services.agent_catalog_service import (
    AgentCatalogService,
)
from agent_harness.core.config import get_settings
from agent_harness.domains.agents.registry.registry import AgentRegistry
from agent_harness.infrastructure.database.session import engine
from agent_harness.infrastructure.lifecycle import (
    create_infrastructure_resources,
)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()

    registry = AgentRegistry(settings.agent_definitions_directory)
    registry.load()
    application.state.agent_registry = registry
    application.state.agent_catalog = AgentCatalogService(registry)

    infrastructure = await create_infrastructure_resources()
    application.state.infrastructure = infrastructure
    try:
        yield
    finally:
        await infrastructure.close()
        await engine.dispose()


def create_application() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        description="Enterprise Agent Execution Platform API",
        version="0.1.0",
        debug=settings.app_debug,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )

    application.include_router(
        api_router,
        prefix=settings.api_v1_prefix,
    )

    return application


app = create_application()
