from __future__ import annotations

import hashlib
import json
import uuid
from collections.abc import Callable
from typing import Any, Protocol

from agent_contracts.digests import compute_bundle_sha256
from control_plane.store import (
    ApprovalView,
    ControlPlaneStore,
    DomainError,
    KillSwitchView,
    RunView,
)


class DbCursor(Protocol):
    def execute(self, sql: str, params: tuple[Any, ...] | None = None) -> None: ...
    def fetchone(self) -> tuple[Any, ...] | None: ...


class DbConnection(Protocol):
    def cursor(self) -> DbCursor: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
    def close(self) -> None: ...


ConnectionFactory = Callable[[], DbConnection]


class PostgresSlice1Repository(ControlPlaneStore):
    """PostgreSQL Slice 1 repository enforcing SoD, CAS, tenant isolation, and audit chaining."""

    def __init__(self, connection_factory: ConnectionFactory) -> None:
        self._connect = connection_factory

    @staticmethod
    def _row_to_run(row: tuple[Any, ...]) -> RunView:
        (
            run_id,
            tenant_id,
            team,
            ticket_ref,
            requester_id,
            mode,
            agent_name,
            agent_version,
            repo,
            target_branch,
            base_commit_sha,
            status,
            trace_id,
            patch_sha256,
            report_sha256,
            bundle_sha256,
            published_commit_sha,
            pr_number,
            pr_url,
        ) = row
        return RunView(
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
            status=status,
            trace_id=trace_id,
            patch_sha256=patch_sha256,
            report_sha256=report_sha256,
            bundle_sha256=bundle_sha256,
            published_commit_sha=published_commit_sha,
            pr_number=pr_number,
            pr_url=pr_url,
        )

    @staticmethod
    def _append_audit_locked(
        cur: DbCursor,
        *,
        tenant_id: str,
        run_id: str,
        actor_id: str,
        event_type: str,
        trace_id: str,
        payload_json: dict[str, Any],
    ) -> None:
        # Serialize chain head writes per tenant to prevent concurrent hash forks.
        cur.execute(
            """
            SELECT event_hash
            FROM audit_trail
            WHERE tenant_id = %s
            ORDER BY seq_id DESC
            LIMIT 1
            FOR UPDATE
            """,
            (tenant_id,),
        )
        head = cur.fetchone()
        prev_hash = head[0] if head else "GENESIS"
        canonical_payload = json.dumps(
            payload_json, sort_keys=True, separators=(",", ":")
        )
        event_hash = hashlib.sha256(
            f"{prev_hash}|{tenant_id}|{run_id}|{event_type}|{canonical_payload}".encode()
        ).hexdigest()
        event_id = f"evt_{uuid.uuid4().hex[:16]}"
        cur.execute(
            """
            INSERT INTO audit_trail (
                event_id, tenant_id, run_id, actor_id, event_type,
                trace_id, payload_json, prev_event_hash, event_hash
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s)
            """,
            (
                event_id,
                tenant_id,
                run_id,
                actor_id,
                event_type,
                trace_id,
                canonical_payload,
                prev_hash,
                event_hash,
            ),
        )

    def get_kill_switch(self, *, tenant_id: str, agent_name: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT is_enabled
                FROM agent_kill_switches
                WHERE tenant_id = %s AND agent_name = %s
                """,
                (tenant_id, agent_name),
            )
            row = cur.fetchone()
            return True if row is None else bool(row[0])
        finally:
            conn.close()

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
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO agent_kill_switches (
                    tenant_id, agent_name, is_enabled, reason, updated_by, updated_at
                )
                VALUES (%s, %s, %s, %s, %s, NOW())
                ON CONFLICT (tenant_id, agent_name) DO UPDATE
                SET is_enabled = EXCLUDED.is_enabled,
                    reason = EXCLUDED.reason,
                    updated_by = EXCLUDED.updated_by,
                    updated_at = NOW()
                RETURNING tenant_id, agent_name, is_enabled, updated_by
                """,
                (tenant_id, agent_name, is_enabled, reason, updated_by),
            )
            row = cur.fetchone()
            if row is None:
                raise DomainError(
                    status_code=500,
                    code="INTERNAL_ERROR",
                    message="Failed to upsert kill switch",
                )
            self._append_audit_locked(
                cur,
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
            conn.commit()
            return KillSwitchView(
                tenant_id=row[0],
                agent_name=row[1],
                is_enabled=bool(row[2]),
                updated_by=row[3],
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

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
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO runs (
                    run_id, tenant_id, team, ticket_ref, requester_id, mode,
                    agent_name, agent_version, repo, target_branch, base_commit_sha,
                    status, trace_id, patch_sha256
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    run_id, tenant_id, team, ticket_ref, requester_id, mode,
                    agent_name, agent_version, repo, target_branch, base_commit_sha,
                    status, trace_id, patch_sha256, report_sha256, bundle_sha256,
                    published_commit_sha, pr_number, pr_url
                """,
                (
                    run_id,
                    tenant_id,
                    team,
                    ticket_ref,
                    requester_id,
                    mode,
                    agent_name,
                    agent_version,
                    repo,
                    target_branch,
                    base_commit_sha,
                    initial_status,
                    trace_id,
                    submitted_patch_sha256,
                ),
            )
            row = cur.fetchone()
            if row is None:
                raise DomainError(
                    status_code=500,
                    code="INTERNAL_ERROR",
                    message="Failed to insert run",
                )
            self._append_audit_locked(
                cur,
                tenant_id=tenant_id,
                run_id=run_id,
                actor_id=requester_id,
                event_type="RUN_CREATED",
                trace_id=trace_id,
                payload_json={
                    "mode": mode,
                    "repo": repo,
                    "target_branch": target_branch,
                },
            )
            conn.commit()
            return self._row_to_run(row)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_run(self, *, tenant_id: str, run_id: str) -> RunView | None:
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT
                    run_id, tenant_id, team, ticket_ref, requester_id, mode,
                    agent_name, agent_version, repo, target_branch, base_commit_sha,
                    status, trace_id, patch_sha256, report_sha256, bundle_sha256,
                    published_commit_sha, pr_number, pr_url
                FROM runs
                WHERE tenant_id = %s AND run_id = %s
                """,
                (tenant_id, run_id),
            )
            row = cur.fetchone()
            return self._row_to_run(row) if row else None
        finally:
            conn.close()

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
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT
                    run_id, tenant_id, team, ticket_ref, requester_id, mode,
                    agent_name, agent_version, repo, target_branch, base_commit_sha,
                    status, trace_id, patch_sha256, report_sha256, bundle_sha256,
                    published_commit_sha, pr_number, pr_url
                FROM runs
                WHERE tenant_id = %s AND run_id = %s
                FOR UPDATE
                """,
                (tenant_id, run_id),
            )
            row = cur.fetchone()
            if row is None:
                raise DomainError(
                    status_code=404,
                    code="RUN_NOT_FOUND",
                    message="Run not found",
                    details={"run_id": run_id},
                )
            run = self._row_to_run(row)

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
            new_status = "ATTESTED_PASSED" if exit_code == 0 else "ATTESTED_FAILED"

            attestation_id = f"att_{uuid.uuid4().hex[:16]}"
            cur.execute(
                """
                INSERT INTO sandbox_attestations (
                    attestation_id, tenant_id, run_id, patch_sha256, report_sha256,
                    exit_code, supervisor_id, supervisor_signature, attested_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::timestamptz)
                """,
                (
                    attestation_id,
                    tenant_id,
                    run_id,
                    patch_sha256,
                    report_sha256,
                    exit_code,
                    supervisor_id,
                    supervisor_signature,
                    attested_at,
                ),
            )
            cur.execute(
                """
                UPDATE runs
                SET patch_sha256 = %s,
                    report_sha256 = %s,
                    bundle_sha256 = %s,
                    status = %s,
                    updated_at = NOW()
                WHERE tenant_id = %s AND run_id = %s
                RETURNING
                    run_id, tenant_id, team, ticket_ref, requester_id, mode,
                    agent_name, agent_version, repo, target_branch, base_commit_sha,
                    status, trace_id, patch_sha256, report_sha256, bundle_sha256,
                    published_commit_sha, pr_number, pr_url
                """,
                (
                    patch_sha256,
                    report_sha256,
                    bundle_sha,
                    new_status,
                    tenant_id,
                    run_id,
                ),
            )
            updated = cur.fetchone()
            if updated is None:
                raise DomainError(
                    status_code=404, code="RUN_NOT_FOUND", message="Run not found"
                )

            self._append_audit_locked(
                cur,
                tenant_id=tenant_id,
                run_id=run_id,
                actor_id=supervisor_id,
                event_type="SANDBOX_ATTESTED",
                trace_id=trace_id,
                payload_json={
                    "attestation_id": attestation_id,
                    "patch_sha256": patch_sha256,
                    "report_sha256": report_sha256,
                    "bundle_sha256": bundle_sha,
                    "exit_code": exit_code,
                    "attested_at": attested_at,
                },
            )
            conn.commit()
            return self._row_to_run(updated)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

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
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT requester_id, bundle_sha256
                FROM runs
                WHERE tenant_id = %s AND run_id = %s
                FOR UPDATE
                """,
                (tenant_id, run_id),
            )
            row = cur.fetchone()
            if row is None:
                raise DomainError(
                    status_code=404,
                    code="RUN_NOT_FOUND",
                    message="Run not found",
                    details={"run_id": run_id},
                )
            requester_id, current_bundle_sha = row[0], row[1]

            if approver_id == requester_id:
                self._append_audit_locked(
                    cur,
                    tenant_id=tenant_id,
                    run_id=run_id,
                    actor_id=approver_id,
                    event_type="SOD_VIOLATION",
                    trace_id=trace_id,
                    payload_json={
                        "requester_id": requester_id,
                        "approver_id": approver_id,
                    },
                )
                conn.commit()
                raise DomainError(
                    status_code=403,
                    code="SOD_VIOLATION",
                    message="Approver cannot be the same principal as requester",
                    details={"run_id": run_id},
                )

            if not current_bundle_sha or expected_bundle_sha256 != current_bundle_sha:
                self._append_audit_locked(
                    cur,
                    tenant_id=tenant_id,
                    run_id=run_id,
                    actor_id=approver_id,
                    event_type="STALE_DIGEST",
                    trace_id=trace_id,
                    payload_json={
                        "expected_bundle_sha256": expected_bundle_sha256,
                        "current_bundle_sha256": current_bundle_sha,
                    },
                )
                conn.commit()
                raise DomainError(
                    status_code=409,
                    code="STALE_DIGEST",
                    message="expected_bundle_sha256 does not match current run bundle_sha256",
                    details={"run_id": run_id},
                )

            approval_id = f"apr_{uuid.uuid4().hex[:16]}"
            new_status = "APPROVED_FOR_PUBLISH" if approved else "REJECTED"
            cur.execute(
                """
                INSERT INTO approvals (
                    approval_id, tenant_id, run_id, requester_id, approver_id,
                    bundle_sha256, approved, rejection_reason
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    approval_id,
                    tenant_id,
                    run_id,
                    requester_id,
                    approver_id,
                    current_bundle_sha,
                    approved,
                    rejection_reason,
                ),
            )
            cur.execute(
                """
                UPDATE runs
                SET status = %s, updated_at = NOW()
                WHERE tenant_id = %s AND run_id = %s AND bundle_sha256 = %s
                RETURNING run_id
                """,
                (new_status, tenant_id, run_id, expected_bundle_sha256),
            )
            if cur.fetchone() is None:
                raise DomainError(
                    status_code=409,
                    code="STALE_DIGEST",
                    message="Concurrent mutation invalidated bundle_sha256",
                    details={"run_id": run_id},
                )

            self._append_audit_locked(
                cur,
                tenant_id=tenant_id,
                run_id=run_id,
                actor_id=approver_id,
                event_type="RUN_APPROVED" if approved else "RUN_REJECTED",
                trace_id=trace_id,
                payload_json={
                    "approval_id": approval_id,
                    "bundle_sha256": current_bundle_sha,
                    "rejection_reason": rejection_reason,
                },
            )
            conn.commit()
            return ApprovalView(
                approval_id=approval_id,
                run_id=run_id,
                bundle_sha256=current_bundle_sha,
                approved=approved,
                status=new_status,
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
