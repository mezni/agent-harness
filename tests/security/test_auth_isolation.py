import time
from typing import Annotated

import jwt
from control_plane.auth import (
    EntraAuthConfig,
    EntraOIDCVerifier,
    Principal,
    get_current_principal,
    require_role,
)
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

SECRET = "local-dev-secret-change-me-0123456789"


def _make_token(
    *, tid: str, oid: str, team: str = "app", roles: list[str] | None = None
) -> str:
    payload = {
        "tid": tid,
        "oid": oid,
        "team": team,
        "roles": roles or ["harness.requester"],
        "aud": "api://agent-harness",
        "iss": "https://login.microsoftonline.com/test-tenant/v2.0",
        "exp": int(time.time()) + 300,
    }
    return jwt.encode(payload, SECRET, algorithm="HS256")


def _build_app() -> FastAPI:
    app = FastAPI()
    cfg = EntraAuthConfig()
    cfg.allow_dev_bearer = True
    cfg.dev_signing_secret = SECRET
    cfg.audience = "api://agent-harness"
    app.state.auth_verifier = EntraOIDCVerifier(cfg)

    @app.get("/v1/me")
    def me(principal: Annotated[Principal, Depends(get_current_principal)]):
        return {
            "tenant_id": principal.tenant_id,
            "team": principal.team,
            "requester_id": principal.requester_id,
        }

    admin_required = require_role("harness.admin")

    @app.post("/v1/admin/kill-switch")
    def kill_switch(_: Annotated[Principal, Depends(admin_required)]):
        return {"ok": True}

    return app


def test_rejects_spoofed_identity_headers() -> None:
    client = TestClient(_build_app())
    token = _make_token(tid="tid-a", oid="oid-dev-1")
    res = client.get(
        "/v1/me",
        headers={"Authorization": f"Bearer {token}", "X-Tenant-Id": "tid-b"},
    )
    assert res.status_code == 400
    assert res.json()["detail"]["code"] == "INVALID_REQUEST"


def test_derives_identity_from_jwt_and_enforces_roles() -> None:
    client = TestClient(_build_app())
    dev_token = _make_token(tid="tid-a", oid="oid-dev-1", roles=["harness.requester"])
    me_res = client.get("/v1/me", headers={"Authorization": f"Bearer {dev_token}"})
    assert me_res.status_code == 200
    assert me_res.json()["tenant_id"] == "tid-a"

    ks_denied = client.post(
        "/v1/admin/kill-switch", headers={"Authorization": f"Bearer {dev_token}"}
    )
    assert ks_denied.status_code == 403
    assert ks_denied.json()["detail"]["code"] == "FORBIDDEN_ROLE"

    admin_token = _make_token(tid="tid-a", oid="oid-admin-1", roles=["harness.admin"])
    ks_ok = client.post(
        "/v1/admin/kill-switch", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert ks_ok.status_code == 200
