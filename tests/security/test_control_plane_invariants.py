import hashlib
import time

import jwt
from control_plane.auth import EntraAuthConfig, EntraOIDCVerifier
from control_plane.db.repository import InMemorySlice1Repository
from control_plane.main import create_app
from fastapi.testclient import TestClient

DEV_SECRET = "local-dev-secret-change-me"
PATCH_SHA = hashlib.sha256(b"diff --git a/app.py b/app.py\n").hexdigest()
REPORT_SHA = hashlib.sha256(b'{"passed":true}').hexdigest()
SIG_HEX = "a" * 64


def _token(*, tid: str, oid: str, roles: list[str], team: str = "app") -> str:
    payload = {
        "tid": tid,
        "oid": oid,
        "team": team,
        "roles": roles,
        "aud": "api://agent-harness",
        "iss": "https://login.microsoftonline.com/test-tenant/v2.0",
        "exp": int(time.time()) + 300,
    }
    return jwt.encode(payload, DEV_SECRET, algorithm="HS256")


def _headers(token: str, trace_id: str = "trc_test_001") -> dict[str, str]:
    return {"Authorization": f"Bearer {token}", "X-Trace-Id": trace_id}


def _client() -> tuple[TestClient, InMemorySlice1Repository]:
    store = InMemorySlice1Repository()
    cfg = EntraAuthConfig()
    cfg.allow_dev_bearer = True
    cfg.dev_signing_secret = DEV_SECRET
    cfg.audience = "api://agent-harness"
    app = create_app(store=store, auth_verifier=EntraOIDCVerifier(cfg))
    return TestClient(app), store


def test_sod_violation_blocks_self_approval() -> None:
    client, _ = _client()
    requester_tok = _token(
        tid="tid-1", oid="user-1", roles=["harness.requester", "harness.approver"]
    )
    supervisor_tok = _token(tid="tid-1", oid="sup-1", roles=["harness.supervisor"])

    create_res = client.post(
        "/v1/runs",
        headers=_headers(requester_tok),
        json={
            "ticket_ref": "INS-101",
            "mode": "managed",
            "repo": "org/insurance-app",
            "target_branch": "main",
            "base_commit_sha": "1111111111111111111111111111111111111111",
        },
    )
    assert create_res.status_code == 201
    run_id = create_res.json()["run_id"]

    attest_res = client.post(
        "/v1/attestations/sandbox",
        headers=_headers(supervisor_tok),
        json={
            "tenant_id": "tid-1",
            "run_id": run_id,
            "patch_sha256": PATCH_SHA,
            "report_sha256": REPORT_SHA,
            "exit_code": 0,
            "supervisor_id": "sup-1",
            "supervisor_signature": SIG_HEX,
            "attested_at": "2027-01-01T00:00:00Z",
        },
    )
    assert attest_res.status_code == 200
    bundle_sha = attest_res.json()["bundle_sha256"]

    approve_res = client.post(
        f"/v1/runs/{run_id}/approve",
        headers=_headers(requester_tok),
        json={"expected_bundle_sha256": bundle_sha, "approved": True},
    )
    assert approve_res.status_code == 403
    assert approve_res.json()["detail"]["code"] == "SOD_VIOLATION"


def test_stale_digest_cas_conflict_and_cross_tenant_404() -> None:
    client, _ = _client()
    req_a = _token(tid="tid-a", oid="user-a", roles=["harness.requester"])
    sup_a = _token(tid="tid-a", oid="sup-a", roles=["harness.supervisor"])
    app_a = _token(tid="tid-a", oid="approver-a", roles=["harness.approver"])
    req_b = _token(tid="tid-b", oid="user-b", roles=["harness.requester"])

    run_id = client.post(
        "/v1/runs",
        headers=_headers(req_a),
        json={
            "ticket_ref": "INS-102",
            "mode": "managed",
            "repo": "org/insurance-app",
            "target_branch": "main",
            "base_commit_sha": "1111111111111111111111111111111111111111",
        },
    ).json()["run_id"]

    # Cross-tenant read must return 404 (no existence leak)
    foreign_get = client.get(f"/v1/runs/{run_id}", headers=_headers(req_b))
    assert foreign_get.status_code == 404
    assert foreign_get.json()["detail"]["code"] == "RUN_NOT_FOUND"

    client.post(
        "/v1/attestations/sandbox",
        headers=_headers(sup_a),
        json={
            "tenant_id": "tid-a",
            "run_id": run_id,
            "patch_sha256": PATCH_SHA,
            "report_sha256": REPORT_SHA,
            "exit_code": 0,
            "supervisor_id": "sup-a",
            "supervisor_signature": SIG_HEX,
            "attested_at": "2027-01-01T00:00:00Z",
        },
    )

    stale_res = client.post(
        f"/v1/runs/{run_id}/approve",
        headers=_headers(app_a),
        json={"expected_bundle_sha256": "f" * 64, "approved": True},
    )
    assert stale_res.status_code == 409
    assert stale_res.json()["detail"]["code"] == "STALE_DIGEST"


def test_kill_switch_blocks_new_runs() -> None:
    client, _ = _client()
    admin_tok = _token(tid="tid-1", oid="admin-1", roles=["harness.admin"])
    req_tok = _token(tid="tid-1", oid="user-1", roles=["harness.requester"])

    ks_res = client.post(
        "/v1/admin/kill-switch",
        headers=_headers(admin_tok),
        json={
            "agent_name": "agent-dev-patch",
            "is_enabled": False,
            "reason": "Incident drill",
        },
    )
    assert ks_res.status_code == 200

    run_res = client.post(
        "/v1/runs",
        headers=_headers(req_tok),
        json={
            "ticket_ref": "INS-103",
            "mode": "managed",
            "repo": "org/insurance-app",
            "target_branch": "main",
            "base_commit_sha": "1111111111111111111111111111111111111111",
        },
    )
    assert run_res.status_code == 403
    assert run_res.json()["detail"]["code"] == "BLOCKED_KILL_SWITCH"
