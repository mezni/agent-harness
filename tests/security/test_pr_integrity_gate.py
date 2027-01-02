import hashlib
import hmac
import json

from fastapi import FastAPI
from fastapi.testclient import TestClient
from publisher.routes import router as publisher_router

SECRET = "test-webhook-secret"


class FakeStore:
    def __init__(self, run: dict | None) -> None:
        self.run = run
        self.events: list[dict] = []

    def get_run_by_repo_and_pr(self, *, repo: str, pr_number: int) -> dict | None:
        return self.run

    def record_audit_event(self, **kwargs) -> None:
        self.events.append(kwargs)


class FakeCheckPublisher:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def post_check_run(self, **kwargs) -> None:
        self.calls.append(kwargs)


def _sign(body: bytes) -> str:
    return (
        "sha256=" + hmac.new(SECRET.encode("utf-8"), body, hashlib.sha256).hexdigest()
    )


def _app(run: dict | None) -> tuple[FastAPI, FakeCheckPublisher, FakeStore]:
    app = FastAPI()
    store = FakeStore(run)
    checks = FakeCheckPublisher()
    app.state.webhook_secret = SECRET
    app.state.store = store
    app.state.check_publisher = checks
    app.include_router(publisher_router)
    return app, checks, store


def test_rejects_invalid_hmac() -> None:
    app, _, _ = _app(None)
    client = TestClient(app)
    body = b'{"action":"opened","repository":{"full_name":"org/app"},"pull_request":{"number":1,"head":{"sha":"abc"}}}'
    res = client.post(
        "/v1/webhooks/github/pr-check",
        content=body,
        headers={"X-Hub-Signature-256": "sha256=bad", "X-GitHub-Event": "pull_request"},
    )
    assert res.status_code == 401


def test_fails_when_head_does_not_match_published_commit_sha() -> None:
    run = {
        "run_id": "run-1",
        "tenant_id": "tid-1",
        "status": "PUBLISHED",
        "bundle_sha256": "b" * 64,
        "published_commit_sha": "1111111111111111111111111111111111111111",
    }
    app, checks, store = _app(run)
    client = TestClient(app)
    payload = {
        "action": "synchronize",
        "repository": {"full_name": "org/app"},
        "pull_request": {
            "number": 108,
            "head": {"sha": "2222222222222222222222222222222222222222"},
        },
    }
    body = json.dumps(payload).encode("utf-8")
    res = client.post(
        "/v1/webhooks/github/pr-check",
        content=body,
        headers={"X-Hub-Signature-256": _sign(body), "X-GitHub-Event": "pull_request"},
    )
    assert res.status_code == 200
    assert res.json()["conclusion"] == "failure"
    assert res.json()["reason"] == "HEAD_MISMATCH_STALE_COMMIT"
    assert checks.calls[-1]["conclusion"] == "failure"
    assert store.events[-1]["event_type"] == "PR_INTEGRITY_CHECK"
