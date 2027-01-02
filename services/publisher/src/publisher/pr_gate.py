from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from typing import Protocol


class PublishLookupStore(Protocol):
    def get_run_by_repo_and_pr(self, *, repo: str, pr_number: int) -> dict | None: ...

    def record_audit_event(
        self,
        *,
        tenant_id: str,
        run_id: str,
        actor_id: str,
        event_type: str,
        payload_json: dict,
    ) -> None: ...


class CheckRunPublisher(Protocol):
    def post_check_run(
        self,
        *,
        repo: str,
        head_sha: str,
        name: str,
        conclusion: str,
        summary: str,
    ) -> None: ...


@dataclass(frozen=True)
class PrCheckResult:
    pr_number: int
    head_sha: str
    expected_sha: str | None
    conclusion: str
    reason: str


def verify_github_hmac(
    raw_body: bytes, signature_header: str | None, secret: str
) -> bool:
    if not signature_header or not secret:
        return False
    prefix = "sha256="
    if not signature_header.startswith(prefix):
        return False
    expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    provided = signature_header[len(prefix) :].strip()
    return hmac.compare_digest(expected, provided)


def evaluate_pr_integrity(
    *,
    store: PublishLookupStore,
    check_publisher: CheckRunPublisher,
    repo: str,
    pr_number: int,
    head_sha: str,
) -> PrCheckResult:
    run = store.get_run_by_repo_and_pr(repo=repo, pr_number=pr_number)
    if run is None:
        summary = f"No governed Agent Harness run found for {repo}#{pr_number}."
        check_publisher.post_check_run(
            repo=repo,
            head_sha=head_sha,
            name="agent-harness/pr-integrity",
            conclusion="failure",
            summary=summary,
        )
        return PrCheckResult(
            pr_number=pr_number,
            head_sha=head_sha,
            expected_sha=None,
            conclusion="failure",
            reason="RUN_NOT_FOUND",
        )

    expected_sha = run.get("published_commit_sha")
    status = run.get("status")
    tenant_id = run["tenant_id"]
    run_id = run["run_id"]

    if status != "PUBLISHED" or not expected_sha:
        reason = "RUN_NOT_PUBLISHED"
        conclusion = "failure"
    elif not hmac.compare_digest(head_sha.lower(), expected_sha.lower()):
        reason = "HEAD_MISMATCH_STALE_COMMIT"
        conclusion = "failure"
    else:
        reason = "HEAD_MATCHES_PUBLISHED_COMMIT"
        conclusion = "success"

    summary = (
        f"run_id={run_id} bundle_sha256={run.get('bundle_sha256')} "
        f"expected_head={expected_sha} actual_head={head_sha} reason={reason}"
    )
    check_publisher.post_check_run(
        repo=repo,
        head_sha=head_sha,
        name="agent-harness/pr-integrity",
        conclusion=conclusion,
        summary=summary,
    )

    store.record_audit_event(
        tenant_id=tenant_id,
        run_id=run_id,
        actor_id="github-app:pr-gate",
        event_type="PR_INTEGRITY_CHECK",
        payload_json={
            "repo": repo,
            "pr_number": pr_number,
            "head_sha": head_sha,
            "expected_sha": expected_sha,
            "conclusion": conclusion,
            "reason": reason,
        },
    )

    return PrCheckResult(
        pr_number=pr_number,
        head_sha=head_sha,
        expected_sha=expected_sha,
        conclusion=conclusion,
        reason=reason,
    )
