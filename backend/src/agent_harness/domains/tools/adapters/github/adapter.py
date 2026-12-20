import base64
from typing import Any

from agent_harness.domains.tools.contracts import ToolAdapter
from agent_harness.domains.tools.models import ToolInvocation

from .client import GitHubClient
from .config import GitHubToolConfig
from .credentials import GitHubCredentialResolver
from ..repository.models import RepositoryOperation
from ..repository.validation import validate_repository_target


class GitHubToolAdapter(ToolAdapter):
    tool_type = "GITHUB"

    def __init__(
        self,
        *,
        config: GitHubToolConfig,
        credential_resolver: GitHubCredentialResolver,
    ) -> None:
        self._config = config
        self._credential_resolver = credential_resolver

    async def health_check(self) -> bool:
        # Provider health should be checked through a controlled
        # readiness mechanism, not by exposing credentials or
        # making an unrestricted API call.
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

        # Platform authorization: verify the canonical repository target
        # matches the trusted invocation.resource_identifier.
        # The adapter configuration allowlist is an additional restriction,
        # not a replacement for platform authorization.
        resource_identifier = invocation.resource_identifier
        if resource_identifier is not None:
            resource_matches = False
            if resource_identifier == target.full_name:
                resource_matches = True
            elif resource_identifier.endswith("/" + target.full_name):
                resource_matches = True
            elif target.full_name + "/" in resource_identifier.split("/", 1)[0] + "/":
                # Check if resource_identifier starts with owner/ and matches repo
                resource_matches = (
                    resource_identifier.startswith("/")
                    or resource_identifier.count("/") >= 1
                ) and resource_identifier.split("/")[1] == target.repository
            if not resource_matches:
                raise PermissionError(
                    "Repository target does not match trusted resource identifier"
                )
        elif target.full_name not in self._config.allowed_repositories:
            # No resource_identifier provided; fall back to config allowlist
            raise PermissionError("Repository is not configured for this tool")

        token = await self._credential_resolver.resolve_token(
            tenant_id=str(invocation.tenant_id),
            credential_reference=self._config.credential_reference,
        )

        client = GitHubClient(
            token=token,
            api_base_url=self._config.api_base_url,
            timeout_seconds=self._config.timeout_seconds,
            max_response_bytes=self._config.max_response_bytes,
        )

        base = (
            f"/repos/{target.owner}/{target.repository}"
        )

        if operation == RepositoryOperation.REPOSITORY_GET:
            return await client.request("GET", base)

        if operation == RepositoryOperation.BRANCH_LIST:
            return await client.request(
                "GET",
                f"{base}/branches",
                params={"per_page": 100},
            )

        if operation == RepositoryOperation.BRANCH_GET:
            branch = arguments["branch"]
            return await client.request(
                "GET",
                f"{base}/branches/{branch}",
            )

        if operation == RepositoryOperation.FILE_READ:
            path = self._validate_file_path(arguments["path"])
            result = await client.request(
                "GET",
                f"{base}/contents/{path}",
                params={"ref": arguments.get("ref", "HEAD")},
            )

            if not isinstance(result, dict):
                raise ValueError("Unexpected file response")

            content = result.get("content", "")
            encoding = result.get("encoding")

            if encoding != "base64":
                raise ValueError("Unsupported file encoding")

            decoded = base64.b64decode(content).decode("utf-8")

            return {
                "path": result.get("path"),
                "sha": result.get("sha"),
                "content": decoded,
            }

        if operation in {
            RepositoryOperation.FILE_CREATE,
            RepositoryOperation.FILE_UPDATE,
        }:
            path = self._validate_file_path(arguments["path"])
            content = arguments["content"].encode("utf-8")

            payload: dict[str, Any] = {
                "message": arguments["message"],
                "content": base64.b64encode(content).decode("ascii"),
                "branch": arguments["branch"],
            }

            if operation == RepositoryOperation.FILE_UPDATE:
                payload["sha"] = arguments["sha"]

            return await client.request(
                "PUT",
                f"{base}/contents/{path}",
                json=payload,
            )

        if operation == RepositoryOperation.COMMIT_LIST:
            return await client.request(
                "GET",
                f"{base}/commits",
                params={
                    "sha": arguments.get("branch"),
                    "per_page": min(arguments.get("limit", 20), 100),
                },
            )

        if operation == RepositoryOperation.ISSUE_CREATE:
            return await client.request(
                "POST",
                f"{base}/issues",
                json={
                    "title": arguments["title"],
                    "body": arguments.get("body", ""),
                    "labels": arguments.get("labels", []),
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
                f"{base}/pulls",
                json={
                    "title": arguments["title"],
                    "head": arguments["head"],
                    "base": arguments["base"],
                    "body": arguments.get("body", ""),
                    "draft": arguments.get("draft", True),
                },
            )

        if operation == RepositoryOperation.PULL_REQUEST_GET:
            return await client.request(
                "GET",
                f"{base}/pulls/{arguments['number']}",
            )

        raise ValueError("Unsupported GitHub operation")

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
