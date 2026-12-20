
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID


def normalize_database_value(value: Any) -> Any:
    if value is None:
        return None

    if isinstance(value, UUID):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, bytes):
        raise ValueError(
            "Binary database values are not supported."
        )

    if isinstance(value, dict):
        return {
            str(key): normalize_database_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            normalize_database_value(item)
            for item in value
        ]

    if isinstance(value, (str, int, float, bool)):
        return value

    raise ValueError(
        "Unsupported database result type."
    )


def serialize_database_rows(
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "rows": [
            {
                key: normalize_database_value(value)
                for key, value in row.items()
            }
            for row in rows
        ],
        "row_count": len(rows),
    }

