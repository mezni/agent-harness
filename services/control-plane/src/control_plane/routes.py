from __future__ import annotations

import hashlib
import uuid
from typing import Literal

from control_plane.auth import Principal, get_current_principal, require_role
from control_plane.store import ControlPlaneStore, DomainError
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field, model_validator

router = APIRouter(prefix="/v1", tags=["control-plane"])


class CreateRunRequest(BaseModel):
    ticket_ref: str = Field(min_length=1, max_length=128)
    mode: Literal["managed", "vscode_submit"]
    agent_name: str = Field(default="agent-dev-patch", min_length=1, max_length=128)
    agent_version: str = Field(default="0.1.0", min_length=1, max_length=64)
    repo: str = Field(min_length=1, max_length=256)
    target_branch: str = Field(default="main", min_length=1, max_length=128)
    base_commit_sha: str = Field(min_length=7, max_length=64)
    submitted_patch: str | None = None

    @model_validator(mode="after")
    def validate_mode_patch(self) -> CreateRunRequest:
        if self.mode == "vscode_submit" and not (
            self.submitted_patch and self.submitted_patch.strip()
        ):
            raise ValueError("submitted_patch is required when mode is vscode_submit")
        return self


class SandboxAttestationRequest(BaseModel):
    tenant_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    patch_sha256: str = Field(min_length=64, max_length=64)
    report_sha256: str = Field(min_length=64, max_length=64)
    exit_code: int
    supervisor_id: str = Field(min_length=1)
    supervisor_signature: str = Field(min_length=1)
    attested_at: str = Field(min_length=1)


class ApproveRunRequest(BaseModel):
    expected_bundle_sha256: str = Field(min_length=64, max_length=64)
    approved: bool
    rejection_reason: str | None = None

    @model_validator(mode="after")
    def validate_rejection_reason(self) -> ApproveRunRequest:
        if not self.approved and not (
            self.rejection_reason and self.rejection_reason.strip()
        ):
            raise ValueError("rejection_reason is required when approved is false")
        return self


class KillSwitchRequest(BaseModel):
    agent_name: str = Field(default="agent-dev-patch", min_length=1, max_length=128)
    is_enabled: bool
    reason: str = Field(min_length=1, max_length=512)


def _trace_id(x_trace_id: str | None) -> str:
    return (x_trace_id or "").strip() or f"trc_{uuid.uuid4().hex[:20]}"


def _store(request: Request) -> ControlPlaneStore:
    store = getattr(request.app.state, "store", None)
    if store is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "STORE_UNAVAILABLE",
                "message": "Control-plane store not initialized",
            },
        )
    return store


def _raise_domain_http(exc: DomainError, trace_id: str) -> HTTPException:
    return HTTPException(
        status_code=exc.status_code,
        detail={
            "code": exc.code,
            "message": exc.message,
            "trace_id": trace_id,
            "details": exc.details,
        },
    )


@router.post("/runs", status_code=status.HTTP_201_CREATED)
def create_run(
    payload: CreateRunRequest,
    request: Request,
    principal: Principal = Depends(require_role("harness.requester")),
    x_trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict:
    trace_id = _trace_id(x_trace_id)
    store = _store(request)

    if not store.get_kill_switch(
        tenant_id=principal.tenant_id, agent_name=payload.agent_name
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "BLOCKED_KILL_SWITCH",
                "message": f"Agent {payload.agent_name} is disabled for tenant {principal.tenant_id}",
                "trace_id": trace_id,
                "details": {"agent_name": payload.agent_name},
            },
        )

    patch_sha = (
        hashlib.sha256(payload.submitted_patch.encode("utf-8")).hexdigest()
        if payload.submitted_patch is not None
        else None
    )

    try:
        run = store.create_run(
            tenant_id=principal.tenant_id,
            team=principal.team,
            requester_id=principal.requester_id,
            ticket_ref=payload.ticket_ref,
            mode=payload.mode,
            agent_name=payload.agent_name,
            agent_version=payload.agent_version,
            repo=payload.repo,
            target_branch=payload.target_branch,
            base_commit_sha=payload.base_commit_sha,
            submitted_patch_sha256=patch_sha,
            trace_id=trace_id,
        )
    except DomainError as exc:
        raise _raise_domain_http(exc, trace_id) from exc

    return {
        "run_id": run.run_id,
        "tenant_id": run.tenant_id,
        "team": run.team,
        "requester_id": run.requester_id,
        "mode": run.mode,
        "status": run.status,
        "trace_id": trace_id,
    }


@router.get("/runs/{run_id}")
def get_run(
    run_id: str,
    request: Request,
    principal: Principal = Depends(get_current_principal),
    x_trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict:
    trace_id = _trace_id(x_trace_id)
    store = _store(request)
    run = store.get_run(tenant_id=principal.tenant_id, run_id=run_id)
    if run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "RUN_NOT_FOUND",
                "message": "Run not found",
                "trace_id": trace_id,
                "details": {"run_id": run_id},
            },
        )
    return run.__dict__


@router.post("/attestations/sandbox")
def attest_sandbox(
    payload: SandboxAttestationRequest,
    request: Request,
    principal: Principal = Depends(require_role("harness.supervisor")),
    x_trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict:
    trace_id = _trace_id(x_trace_id)
    if payload.tenant_id != principal.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "FORBIDDEN_TENANT",
                "message": "Supervisor attestation tenant does not match verified token tenant",
                "trace_id": trace_id,
                "details": {"run_id": payload.run_id},
            },
        )

    store = _store(request)
    try:
        run = store.record_sandbox_attestation(
            tenant_id=principal.tenant_id,
            run_id=payload.run_id,
            patch_sha256=payload.patch_sha256,
            report_sha256=payload.report_sha256,
            exit_code=payload.exit_code,
            supervisor_id=payload.supervisor_id,
            supervisor_signature=payload.supervisor_signature,
            attested_at=payload.attested_at,
            trace_id=trace_id,
        )
    except DomainError as exc:
        raise _raise_domain_http(exc, trace_id) from exc

    return {
        "run_id": run.run_id,
        "bundle_sha256": run.bundle_sha256,
        "status": run.status,
        "trace_id": trace_id,
    }


@router.post("/runs/{run_id}/approve")
def approve_run(
    run_id: str,
    payload: ApproveRunRequest,
    request: Request,
    principal: Principal = Depends(require_role("harness.approver")),
    x_trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict:
    trace_id = _trace_id(x_trace_id)
    store = _store(request)
    try:
        approval = store.record_approval(
            tenant_id=principal.tenant_id,
            approver_id=principal.requester_id,
            run_id=run_id,
            expected_bundle_sha256=payload.expected_bundle_sha256,
            approved=payload.approved,
            rejection_reason=payload.rejection_reason,
            trace_id=trace_id,
        )
    except DomainError as exc:
        raise _raise_domain_http(exc, trace_id) from exc

    return {
        "approval_id": approval.approval_id,
        "run_id": approval.run_id,
        "bundle_sha256": approval.bundle_sha256,
        "approved": approval.approved,
        "status": approval.status,
        "trace_id": trace_id,
    }


@router.post("/admin/kill-switch")
def toggle_kill_switch(
    payload: KillSwitchRequest,
    request: Request,
    principal: Principal = Depends(require_role("harness.admin")),
    x_trace_id: str | None = Header(default=None, alias="X-Trace-Id"),
) -> dict:
    trace_id = _trace_id(x_trace_id)
    store = _store(request)
    view = store.set_kill_switch(
        tenant_id=principal.tenant_id,
        agent_name=payload.agent_name,
        is_enabled=payload.is_enabled,
        reason=payload.reason,
        updated_by=principal.requester_id,
        trace_id=trace_id,
    )
    return {
        "tenant_id": view.tenant_id,
        "agent_name": view.agent_name,
        "is_enabled": view.is_enabled,
        "updated_by": view.updated_by,
        "trace_id": trace_id,
    }
