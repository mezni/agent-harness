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


class GitLabClient:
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

        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                follow_redirects=False,
                trust_env=False,
            ) as client:
                async with client.stream(
                    method,
                    url,
                    headers={"PRIVATE-TOKEN": self._token},
                    params=params,
                    json=json,
                ) as response:
                    if response.status_code == 401:
                        raise RepositoryAuthenticationError(
                            "GitLab authentication failed"
                        )

                    if response.status_code == 403:
                        raise RepositoryPermissionError(
                            "GitLab operation is not permitted"
                        )

                    if response.status_code == 404:
                        raise RepositoryNotFoundError(
                            "GitLab resource not found"
                        )

                    if response.status_code == 429:
                        raise RepositoryRateLimitError(
                            "GitLab API rate limit exceeded"
                        )

                    if response.status_code >= 500:
                        raise RepositoryProviderUnavailableError(
                            "GitLab service unavailable"
                        )

                    if response.is_error:
                        raise RepositoryResponseError(
                            f"GitLab API returned HTTP "
                            f"{response.status_code}"
                        )

                    body = bytearray()

                    async for chunk in response.aiter_bytes():
                        body.extend(chunk)

                        if len(body) > self._max_response_bytes:
                            raise RepositoryResponseError(
                                "GitLab response exceeds configured limit"
                            )

            if not body:
                return {}

            result = httpx.Response(
                status_code=200,
                content=bytes(body),
            ).json()

            if not isinstance(result, (dict, list)):
                raise RepositoryResponseError(
                    "Unexpected GitLab response format"
                )

            return result

        except httpx.TimeoutException as exc:
            raise RepositoryProviderUnavailableError(
                "GitLab request timed out"
            ) from exc

        except httpx.TransportError as exc:
            raise RepositoryProviderUnavailableError(
                "GitLab transport failure"
            ) from exc
