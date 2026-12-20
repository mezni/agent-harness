from uuid import uuid4

from agent_harness.infrastructure.messaging.contracts import MessageEnvelope


def test_message_envelope_has_unique_message_id() -> None:
    first = MessageEnvelope(
        message_type="execution.requested",
        payload={"execution_id": str(uuid4())},
    )

    second = MessageEnvelope(
        message_type="execution.requested",
        payload={"execution_id": str(uuid4())},
    )

    assert first.message_id != second.message_id
    assert first.schema_version == 1
