from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class RepositoryOperation(StrEnum):
    REPOSITORY_GET = "repository.get"
    REPOSITORY_LIST = "repository.list"

    BRANCH_LIST = "branch.list"
    BRANCH_GET = "branch.get"

    FILE_READ = "file.read"
    FILE_CREATE = "file.create"
    FILE_UPDATE = "file.update"

    COMMIT_LIST = "commit.list"

    ISSUE_GET = "issue.get"
    ISSUE_CREATE = "issue.create"
    ISSUE_LIST = "issue.list"

    PULL_REQUEST_GET = "pull_request.get"
    PULL_REQUEST_CREATE = "pull_request.create"
    PULL_REQUEST_LIST = "pull_request.list"


@dataclass(frozen=True)
class RepositoryTarget:
    owner: str
    repository: str

    @property
    def full_name(self) -> str:
        return f"{self.owner}/{self.repository}"


@dataclass(frozen=True)
class RepositoryOperationRequest:
    operation: RepositoryOperation
    target: RepositoryTarget
    parameters: dict[str, Any]
