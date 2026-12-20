from dataclasses import dataclass
from uuid import UUID

from agent_harness.core.contracts.model_client import ModelUsage


@dataclass(frozen=True)
class ModelUsageRecord:
    tenant_id: UUID
    execution_id: UUID
    agent_id: str
    provider: str
    model_id: str
    usage: ModelUsage


class UsageRecorder:
    async def record(
        self,
        record: ModelUsageRecord,
    ) -> None:
        # Persistence will be added in the metering workstream.
        raise NotImplementedError
