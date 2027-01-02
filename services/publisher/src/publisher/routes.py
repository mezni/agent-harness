from __future__ import annotations

import os
from typing import Any

from fastapi import APIRouter, Header, HTTPException, Request, status
from publisher.pr_gate import evaluate_pr_integrity, verify_github_hmac
from pydantic import BaseModel

router = APIRouter(prefix="/v1/webhooks/github", tags=["publisher-webhooks"])


class PullRequestRef(BaseModel):
    number: int
    head: dict[str, Any]


class RepoRef(BaseModel):
    full_name: str


class PullRequestWebhookPayload(BaseModel):
    action: str = "synchronize"
    repository: RepoRef
    pull_request: PullRequestRef


@router.post("/pr-check")
async def github_pr_check(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None, alias="X-Hub-Signature-256"),
    x_github_event: str | None = Header(default=None, alias="X-GitHub-Event"),
) -> dict:
    raw_body = await request.body()
    secret = getattr(
        request.app.state, "webhook_secret", os.getenv("GITHUB_WEBHOOK_SECRET", "")
    )

    if not verify_github_hmac(raw_body, x_hub_signature_256, secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "INVALID_WEBHOOK_SIGNATURE",
                "message": "HMAC verification failed",
            },
        )

    if x_github_event not in (None, "pull_request", "check_suite"):
        return {"ignored": True, "event": x_github_event}

    payload = PullRequestWebhookPayload.model_validate_json(raw_body)
    head_sha = str(payload.pull_request.head.get("sha") or "").strip()
    if not head_sha:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "INVALID_REQUEST",
                "message": "Missing pull_request.head.sha",
            },
        )

    store = request.app.state.store
    check_publisher = request.app.state.check_publisher

    result = evaluate_pr_integrity(
        store=store,
        check_publisher=check_publisher,
        repo=payload.repository.full_name,
        pr_number=payload.pull_request.number,
        head_sha=head_sha,
    )
    return result.__dict__
