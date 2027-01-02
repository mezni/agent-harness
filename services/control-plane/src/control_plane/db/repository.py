from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass

from agent_contracts.digests import compute_bundle_sha256
from control_plane.store import (
    ApprovalView,
    ControlPlaneStore,
    DomainError,
    KillSwitchView,
    RunView,
)


@dataclass
class AuditEvent:
    seq_id: int
    event_id: str
    tenant_id: str
    run_id: str
    actor_id: str
    event_type: str
    trace_id: str
    payload_json: dict
    prev_event_hash: str
    event_hash: str


class InMemorySlice1Repository(ControlPlaneStore):
    """Deterministic Slice 1 repository enforcing SoD, CAS, tenant isolation, and hash-chained audit."""

    def __init__(self) -> None:
        self._runs: dict[tuple[str, str], RunView] = {}
        self._approvals: list[ApprovalView] = []
        self._kill_switches: dict[tuple[str, str], KillSwitchView] = {}
        self._audit: list[AuditEvent] = []

    def _append_audit(
        self,
        *,
        tenant_id: str,
        run_id: str,
        actor_id: str,
        event_type: str,
        trace_id: str,
        payload_json: dict,
    ) -> None:
        prev_hash = self._audit[-1].event_hash if self._audit else "GENESIS"
        canonical_payload = json.dumps(
            payload_json, sort_keys=True, separators=(",", ":")
        )
        event_hash = hashlib.sha256(
            f"{prev_hash}|{tenant_id}|{run_id}|{event_type}|{canonical_payload}".encode()
        ).hexdigest()
        self._audit.append(
            AuditEvent(
                seq_id=len(self._audit) + 1,
                event_id=f"evt_{uuid.uuid4().hex[:16]}",
                tenant_id=tenant_id,
                run_id=run_id,
                actor_id=actor_id,
                event_type=event_type,
                trace_id=trace_id,
                payload_json=payload_json,
                prev_event_hash=prev_hash,
                event_hash=event_hash,
            )
        )

    def get_kill_switch(self, *, tenant_id: str, agent_name: str) -> bool:
        entry = self._kill_switches.get((tenant_id, agent_name))
        return True if entry is None else entry.is_enabled

    def set_kill_switch(
        self,
        *,
        tenant_id: str,
        agent_name: str,
        is_enabled: bool,
        reason: str,
        updated_by: str,
        trace_id: str,
    ) -> KillSwitchView:
        view = KillSwitchView(
            tenant_id=tenant_id,
            agent_name=agent_name,
            is_enabled=is_enabled,
            updated_by=updated_by,
        )
        self._kill_switches[(tenant_id, agent_name)] = view
        self._append_audit(
            tenant_id=tenant_id,
            run_id="kill-switch",
            actor_id=updated_by,
            event_type="KILL_SWITCH_UPDATED",
            trace_id=trace_id,
            payload_json={
                "agent_name": agent_name,
                "is_enabled": is_enabled,
                "reason": reason,
            },
        )
        return view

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
    ) -> RunView:
        run_id = f"run_{uuid.uuid4().hex[:16]}"
        initial_status = "PENDING_ATTESTATION" if mode == "vscode_submit" else "QUEUED"
        run = RunView(
            run_id=run_id,
            tenant_id=tenant_id,
            team=team,
            ticket_ref=ticket_ref,
            requester_id=requester_id,
            mode=mode,
            agent_name=agent_name,
            agent_version=agent_version,
            repo=repo,
            target_branch=target_branch,
            base_commit_sha=base_commit_sha,
            status=initial_status,
            trace_id=trace_id,
            patch_sha256=submitted_patch_sha256,
        )
        self._runs[(tenant_id, run_id)] = run
        self._append_audit(
            tenant_id=tenant_id,
            run_id=run_id,
            actor_id=requester_id,
            event_type="RUN_CREATED",
            trace_id=trace_id,
            payload_json={"mode": mode, "repo": repo, "target_branch": target_branch},
        )
        return run

    def get_run(self, *, tenant_id: str, run_id: str) -> RunView | None:
        return self._runs.get((tenant_id, run_id))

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
    ) -> RunView:
        run = self._runs.get((tenant_id, run_id))
        if run is None:
            raise DomainError(
                status_code=404,
                code="RUN_NOT_FOUND",
                message="Run not found",
                details={"run_id": run_id},
            )

        if (
            run.mode == "vscode_submit"
            and run.patch_sha256
            and run.patch_sha256 != patch_sha256
        ):
            raise DomainError(
                status_code=409,
                code="PATCH_DIGEST_MISMATCH",
                message="Attested patch_sha256 does not match submitted patch",
                details={"run_id": run_id},
            )

        bundle_sha = compute_bundle_sha256(
            agent_version=run.agent_version,
            base_commit_sha=run.base_commit_sha,
            patch_sha256=patch_sha256,
            repo=run.repo,
            report_sha256=report_sha256,
            run_id=run.run_id,
            target_branch=run.target_branch,
        )
        run.patch_sha256 = patch_sha256
        run.report_sha256 = report_sha256
        run.bundle_sha256 = bundle_sha
        run.status = "ATTESTED_PASSED" if exit_code == 0 else "ATTESTED_FAILED"

        self._append_audit(
            tenant_id=tenant_id,
            run_id=run_id,
            actor_id=supervisor_id,
            event_type="SANDBOX_ATTESTED",
            trace_id=trace_id,
            payload_json={
                "patch_sha256": patch_sha256,
                "report_sha256": report_sha256,
                "bundle_sha256": bundle_sha,
                "exit_code": exit_code,
                "attested_at": attested_at,
            },
        )
        return run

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
    ) -> ApprovalView:
        run = self._runs.get((tenant_id, run_id))
        if run is None:
            raise DomainError(
                status_code=404,
                code="RUN_NOT_FOUND",
                message="Run not found",
                details={"run_id": run_id},
            )

        # Mirror DB CHECK (approver_id <> requester_id) at the domain layer.
        if approver_id == run.requester_id:
            self._append_audit(
                tenant_id=tenant_id,
                run_id=run_id,
                actor_id=approver_id,
                event_type="SOD_VIOLATION",
                trace_id=trace_id,
                payload_json={
                    "requester_id": run.requester_id,
                    "approver_id": approver_id,
                },
            )
            raise DomainError(
                status_code=403,
                code="SOD_VIOLATION",
                message="Approver cannot be the same principal as requester",
                details={"run_id": run_id},
            )

        if not run.bundle_sha256 or expected_bundle_sha256 != run.bundle_sha256:
            self._append_audit(
                tenant_id=tenant_id,
                run_id=run_id,
                actor_id=approver_id,
                event_type="STALE_DIGEST",
                trace_id=trace_id,
                payload_json={
                    "expected_bundle_sha256": expected_bundle_sha256,
                    "current_bundle_sha256": run.bundle_sha256,
                },
            )
            raise DomainError(
                status_code=409,
                code="STALE_DIGEST",
                message="expected_bundle_sha256 does not match current run bundle_sha256",
                details={"run_id": run_id},
            )

        approval = ApprovalView(
            approval_id=f"apr_{uuid.uuid4().hex[:16]}",
            run_id=run_id,
            bundle_sha256=run.bundle_sha256,
            approved=approved,
            status="APPROVED_FOR_PUBLISH" if approved else "REJECTED",
        )
        self._approvals.append(approval)
        run.status = approval.status

        self._append_audit(
            tenant_id=tenant_id,
            run_id=run_id,
            actor_id=approver_id,
            event_type="RUN_APPROVED" if approved else "RUN_REJECTED",
            trace_id=trace_id,
            payload_json={
                "approval_id": approval.approval_id,
                "bundle_sha256": run.bundle_sha256,
                "rejection_reason": rejection_reason,
            },
        )
        return approval
