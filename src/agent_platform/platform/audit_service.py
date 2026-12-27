import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class AuditService:
    """Writes structured audit events to a JSON Lines file."""

    def __init__(self, audit_file: Path) -> None:
        self.audit_file = audit_file
        self.audit_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def record_event(
        self,
        event_type: str,
        client_id: str,
        details: dict[str, Any],
    ) -> dict[str, Any]:
        """Record an audit event and return the recorded event."""

        if not event_type.strip():
            raise ValueError("Event type cannot be empty")

        if not client_id.strip():
            raise ValueError("Client ID cannot be empty")

        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "event_type": event_type,
            "client_id": client_id,
            "details": details,
        }

        with self.audit_file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")

        return event
