from __future__ import annotations

import uuid

from control_plane.auth import EntraAuthConfig, EntraOIDCVerifier
from control_plane.db.repository import InMemorySlice1Repository
from control_plane.routes import router as control_plane_router
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


def create_app(
    *,
    store: InMemorySlice1Repository | None = None,
    auth_verifier: EntraOIDCVerifier | None = None,
) -> FastAPI:
    app = FastAPI(title="Agent Harness Control Plane", version="0.1.0")
    app.state.store = store or InMemorySlice1Repository()
    app.state.auth_verifier = auth_verifier or EntraOIDCVerifier(EntraAuthConfig())

    @app.middleware("http")
    async def trace_correlation_middleware(request: Request, call_next):
        trace_id = (
            request.headers.get("X-Trace-Id") or ""
        ).strip() or f"trc_{uuid.uuid4().hex[:20]}"
        request.state.trace_id = trace_id
        response = await call_next(request)
        response.headers["X-Trace-Id"] = trace_id
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        trace_id = getattr(request.state, "trace_id", f"trc_{uuid.uuid4().hex[:20]}")
        return JSONResponse(
            status_code=500,
            content={
                "detail": {
                    "code": "INTERNAL_ERROR",
                    "message": "Unhandled control-plane error",
                    "trace_id": trace_id,
                }
            },
            headers={"X-Trace-Id": trace_id},
        )

    app.include_router(control_plane_router)
    return app
