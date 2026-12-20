
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from agent_harness.domains.tools.adapters.database.config import (
    DatabaseOperationMode,
)
from agent_harness.domains.tools.adapters.database.exceptions import (
    DatabaseQueryNotFoundError,
)


@dataclass(frozen=True)
class DatabaseQueryDefinition:
    query_id: str
    tool_id: str
    database_id: str

    sql: str
    operation_mode: DatabaseOperationMode

    required_parameters: frozenset[str]
    allowed_parameters: frozenset[str]

    def validate_parameters(
        self,
        parameters: Mapping[str, Any],
    ) -> None:
        supplied = set(parameters)

        missing = self.required_parameters - supplied
        unexpected = supplied - self.allowed_parameters

        if missing:
            raise ValueError("Required query parameters are missing.")

        if unexpected:
            raise ValueError("Unexpected query parameters were supplied.")


class DatabaseQueryCatalog:
    def __init__(self) -> None:
        self._queries: dict[str, DatabaseQueryDefinition] = {}

    def register(
        self,
        definition: DatabaseQueryDefinition,
    ) -> None:
        if definition.query_id in self._queries:
            raise ValueError("Query definition already registered.")

        if not definition.sql.strip():
            raise ValueError("SQL template cannot be empty.")

        if not definition.allowed_parameters.issuperset(
            definition.required_parameters
        ):
            raise ValueError(
                "Required parameters must be allowed parameters."
            )

        self._queries[definition.query_id] = definition

    def get(self, query_id: str) -> DatabaseQueryDefinition:
        definition = self._queries.get(query_id)

        if definition is None:
            raise DatabaseQueryNotFoundError(
                "Approved database query was not found."
            )

        return definition

