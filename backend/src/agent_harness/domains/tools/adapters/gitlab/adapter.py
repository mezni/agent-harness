from typing import Any
from urllib.parse import quote

from agent_harness.domains.tools.contracts import ToolAdapter
from agent_harness.domains.tools.models import ToolInvocation

from ..repository.models import RepositoryOperation
from ..repository.validation import validate_repository_target
from .client import GitLabClient
from .config import GitLabToolConfig
from .credentials import GitLabCredentialResolver


class GitLabToolAdapter(ToolAdapter):
    tool_type = "GITLAB"

    def __init__(
        self,
        *,
        config: GitLabToolConfig,
        credential_resolver: GitLabCredentialResolver,
    ) -> None:
        self._config = config
        self._credential_resolver = credential_resolver

    async def health_check(self) -> bool:
        return True

    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]:
        if invocation.tool_id != self._config.tool_id:
            raise ValueError("Tool configuration mismatch")

        arguments = invocation.arguments
        operation = RepositoryOperation(arguments["operation"])

        target = validate_repository_target(
            arguments["owner"],
            arguments["repository"],
        )

        if target.full_name not in self._config.allowed_repositories:
            raise PermissionError("Repository is not configured for this tool")

        project_id = quote(target.full_name, safe="")
        base = f"/projects/{project_id}"

        token = await self._credential_resolver.resolve_token(
            tenant_id=str(invocation.tenant_id),
            credential_reference=self._config.credential_reference,
        )

        client = GitLabClient(
            token=token,
            api_base_url=self._config.api_base_url,
            timeout_seconds=self._config.timeout_seconds,
            max_response_bytes=self._config.max_response_bytes,
        )

        if operation == RepositoryOperation.REPOSITORY_GET:
            return await client.request("GET", base)

        if operation == RepositoryOperation.BRANCH_LIST:
            return await client.request(
                "GET",
                f"{base}/repository/branches",
                params={"per_page": 100},
            )

        if operation == RepositoryOperation.BRANCH_GET:
            branch = quote(arguments["branch"], safe="")
            return await client.request(
                "GET",
                f"{base}/repository/branches/{branch}",
            )

        if operation == RepositoryOperation.FILE_READ:
            path = quote(
                self._validate_file_path(arguments["path"]),
                safe="",
            )
            return await client.request(
                "GET",
                f"{base}/repository/files/{path}",
                params={"ref": arguments.get("ref", "HEAD")},
            )

        if operation in {
            RepositoryOperation.FILE_CREATE,
            RepositoryOperation.FILE_UPDATE,
        }:
            path = quote(
                self._validate_file_path(arguments["path"]),
                safe="",
            )

            action = (
                "create"
                if operation == RepositoryOperation.FILE_CREATE
                else "update"
            )

            return await client.request(
                "POST",
                f"{base}/repository/commits",
                json={
                    "branch": arguments["branch"],
                    "commit_message": arguments["message"],
                    "actions": [
                        {
                            "action": action,
                            "file_path": self._validate_file_path(
                                arguments["path"]
                            ),
                            "content": arguments["content"],
                        }
                    ],
                },
            )

        if operation == RepositoryOperation.COMMIT_LIST:
            return await client.request(
                "GET",
                f"{base}/repository/commits",
                params={
                    "ref_name": arguments.get("branch"),
                    "per_page": min(arguments.get("limit", 20), 100),
                },
            )

        if operation == RepositoryOperation.ISSUE_CREATE:
            return await client.request(
                "POST",
                f"{base}/issues",
                json={
                    "title": arguments["title"],
                    "description": arguments.get("body", ""),
                    "labels": ",".join(arguments.get("labels", [])),
                },
            )

        if operation == RepositoryOperation.ISSUE_GET:
            return await client.request(
                "GET",
                f"{base}/issues/{arguments['issue_number']}",
            )

        if operation == RepositoryOperation.PULL_REQUEST_CREATE:
            return await client.request(
                "POST",
                f"{base}/merge_requests",
                json={
                    "title": arguments["title"],
                    "source_branch": arguments["head"],
                    "target_branch": arguments["base"],
                    "description": arguments.get("body", ""),
                    "draft": arguments.get("draft", True),
                },
            )

        if operation == RepositoryOperation.PULL_REQUEST_GET:
            return await client.request(
                "GET",
                f"{base}/merge_requests/{arguments['number']}",
            )

        raise ValueError("Unsupported GitLab operation")

    @staticmethod
    def _validate_file_path(path: str) -> str:
        if not isinstance(path, str):
            raise ValueError("File path must be a string")

        normalized = path.strip("/")
        parts = normalized.split("/")

        if (
            not normalized
            or any(part in {"", ".", ".."} for part in parts)
            or "\\" in normalized
        ):
            raise ValueError("Invalid repository file path")

        return normalized
