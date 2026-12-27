import json
from datetime import datetime
from pathlib import Path

import pytest

from agent_platform.platform.audit_service import AuditService


def test_record_audit_event(tmp_path: Path) -> None:
    audit_file = tmp_path / "logs" / "audit.jsonl"
    audit = AuditService(audit_file)

    event = audit.record_event(
        event_type="agent.execution_context.created",
        client_id="client-alpha",
        details={
            "agent_id": "python-security-reviewer",
            "capability": "security-review",
        },
    )

    assert event["event_type"] == "agent.execution_context.created"
    assert event["client_id"] == "client-alpha"
    assert audit_file.is_file()


def test_audit_event_is_valid_json(tmp_path: Path) -> None:
    audit_file = tmp_path / "audit.jsonl"
    audit = AuditService(audit_file)

    audit.record_event(
        event_type="agent.routed",
        client_id="client-alpha",
        details={"agent_id": "python-architect"},
    )

    saved_event = json.loads(
        audit_file.read_text(encoding="utf-8").strip()
    )

    assert saved_event["event_type"] == "agent.routed"
    assert saved_event["details"]["agent_id"] == "python-architect"


def test_audit_event_contains_utc_timestamp(
    tmp_path: Path,
) -> None:
    audit = AuditService(tmp_path / "audit.jsonl")

    event = audit.record_event(
        event_type="agent.routed",
        client_id="client-alpha",
        details={},
    )

    timestamp = datetime.fromisoformat(event["timestamp"])

    assert timestamp.tzinfo is not None
    assert timestamp.utcoffset().total_seconds() == 0


def test_multiple_events_are_appended(tmp_path: Path) -> None:
    audit_file = tmp_path / "audit.jsonl"
    audit = AuditService(audit_file)

    audit.record_event("agent.routed", "client-alpha", {})
    audit.record_event("agent.execution_context.created", "client-alpha", {})

    lines = audit_file.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 2


def test_empty_event_type_is_rejected(tmp_path: Path) -> None:
    audit = AuditService(tmp_path / "audit.jsonl")

    with pytest.raises(ValueError):
        audit.record_event("", "client-alpha", {})


def test_empty_client_id_is_rejected(tmp_path: Path) -> None:
    audit = AuditService(tmp_path / "audit.jsonl")

    with pytest.raises(ValueError):
        audit.record_event("agent.routed", "", {})
