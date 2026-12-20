import re

from .models import RepositoryTarget


_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")


def validate_identifier(value: str, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")

    normalized = value.strip()

    if not _IDENTIFIER_PATTERN.fullmatch(normalized):
        raise ValueError(f"Invalid {field}")

    if normalized in {".", ".."}:
        raise ValueError(f"Invalid {field}")

    return normalized


def validate_repository_target(
    owner: str,
    repository: str,
) -> RepositoryTarget:
    return RepositoryTarget(
        owner=validate_identifier(owner, "owner"),
        repository=validate_identifier(repository, "repository"),
    )
