from typing import Any

import httpx

from ..repository.exceptions import (
    RepositoryAuthenticationError,
    RepositoryNotFoundError,
    RepositoryPermissionError,
    RepositoryProviderUnavailableError,
    RepositoryRateLimitError,
    RepositoryResponseError,
)


class GitHubClient:
    def __init__(
        self,
        *,
        token: str,
        api_base_url: str,
        timeout_seconds: float,
        max_response_bytes: int,
    ) -> None:
        self._token = token
        self._api_base_url = api_base_url.rstrip("/")
        self._timeout = timeout_seconds
        self._max_response_bytes = max_response_bytes

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any] | list[Any]:
        if not path.startswith("/"):
            raise ValueError("API path must be absolute")

        url = f"{self._api_base_url}{path}"

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self._token}",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                follow_redirects=False,
                trust_env=False,
            ) as client:
                async with client.stream(
                    method,
                    url,
                    headers=headers,
                    params=params,
                    json=json,
                ) as response:
                    if response.status_code == 401:
                        raise RepositoryAuthenticationError(
                            "GitHub authentication failed"
                        )

                    if response.status_code == 403:
                        if response.headers.get(
                            "X-RateLimit-Remaining"
                        ) == "0":
                            raise RepositoryRateLimitError(
                                "GitHub API rate limit exceeded"
                            )

                        raise RepositoryPermissionError(
                            "GitHub operation is not permitted"
                        )

                    if response.status_code == 404:
                        raise RepositoryNotFoundError(
                            "GitHub resource not found"
                        )

                    if response.status_code >= 500:
                        raise RepositoryProviderUnavailableError(
                            "GitHub service unavailable"
                        )

                    if response.is_error:
                        raise RepositoryResponseError(
                            f"GitHub API returned HTTP "
                            f"{response.status_code}"
                        )

                    body = bytearray()

                    async for chunk in response.aiter_bytes():
                        body.extend(chunk)

                        if len(body) > self._max_response_bytes:
                            raise RepositoryResponseError(
                                "GitHub response exceeds configured limit"
                            )

            if not body:
                return {}

            result = httpx.Response(
                status_code=200,
                content=bytes(body),
            ).json()

            if not isinstance(result, (dict, list)):
                raise RepositoryResponseError(
                    "Unexpected GitHub response format"
                )

            return result

        except httpx.TimeoutException as exc:
            raise RepositoryProviderUnavailableError(
                "GitHub request timed out"
            ) from exc

        except httpx.TransportError as exc:
            raise RepositoryProviderUnavailableError(
                "GitHub transport failure"
            ) from exc
