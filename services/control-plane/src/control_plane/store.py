from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class DomainError(Exception):
    """Domain invariant violation mapped to the canonical API error envelope."""

    def __init__(
        self,
        *,
        status_code: int,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details or {}


@dataclass
class RunView:
    run_id: str
    tenant_id: str
    team: str
    ticket_ref: str
    requester_id: str
    mode: str
    agent_name: str
    agent_version: str
    repo: str
    target_branch: str
    base_commit_sha: str
    status: str
    trace_id: str
    patch_sha256: str | None = None
    report_sha256: str | None = None
    bundle_sha256: str | None = None
    published_commit_sha: str | None = None
    pr_number: int | None = None
    pr_url: str | None = None


@dataclass
class ApprovalView:
    approval_id: str
    run_id: str
    bundle_sha256: str
    approved: bool
    status: str


@dataclass
class KillSwitchView:
    tenant_id: str
    agent_name: str
    is_enabled: bool
    updated_by: str


class ControlPlaneStore(Protocol):
    def get_kill_switch(self, *, tenant_id: str, agent_name: str) -> bool: ...

    def set_kill_switch(
        self,
        *,
        tenant_id: str,
        agent_name: str,
        is_enabled: bool,
        reason: str,
        updated_by: str,
        trace_id: str,
    ) -> KillSwitchView: ...

    def create_run(
        self,
        *,
        tenant_id: str,
        team: str,
        requester_id: str,
        ticket_ref: str,
        mode: str,
        agent_name: str,
        agent_version: str,
        repo: str,
        target_branch: str,
        base_commit_sha: str,
        submitted_patch_sha256: str | None,
        trace_id: str,
    ) -> RunView: ...

    def get_run(self, *, tenant_id: str, run_id: str) -> RunView | None: ...

    def record_sandbox_attestation(
        self,
        *,
        tenant_id: str,
        run_id: str,
        patch_sha256: str,
        report_sha256: str,
        exit_code: int,
        supervisor_id: str,
        supervisor_signature: str,
        attested_at: str,
        trace_id: str,
    ) -> RunView: ...

    def record_approval(
        self,
        *,
        tenant_id: str,
        approver_id: str,
        run_id: str,
        expected_bundle_sha256: str,
        approved: bool,
        rejection_reason: str | None,
        trace_id: str,
    ) -> ApprovalView: ...
