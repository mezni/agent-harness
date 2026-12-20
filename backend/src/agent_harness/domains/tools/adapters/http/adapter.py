from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from agent_harness.domains.tools.adapters.http.config import (
    HttpToolConfig,
)
from agent_harness.domains.tools.adapters.http.credentials import (
    CredentialResolver,
)
from agent_harness.domains.tools.adapters.http.destination_policy import (
    DestinationPolicy,
)
from agent_harness.domains.tools.models import ToolInvocation

logger = logging.getLogger(__name__)


class HttpAdapterError(Exception):
    """Sanitized HTTP adapter failure."""


class HttpApiToolAdapter:
    tool_type = "REST_API"

    def __init__(
        self,
        *,
        config: HttpToolConfig,
        destination_policy: DestinationPolicy,
        credential_resolver: CredentialResolver,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._config = config
        self._destination_policy = destination_policy
        self._credential_resolver = credential_resolver

        self._owns_client = client is None

        self._client = client or httpx.AsyncClient(
            verify=True,
            follow_redirects=False,
            trust_env=False,
            timeout=httpx.Timeout(
                connect=config.connect_timeout_seconds,
                read=config.read_timeout_seconds,
                write=config.write_timeout_seconds,
                pool=config.pool_timeout_seconds,
            ),
            limits=httpx.Limits(
                max_connections=50,
                max_keepalive_connections=20,
            ),
        )

    async def execute(
        self,
        invocation: ToolInvocation,
    ) -> dict[str, Any]:
        if invocation.tool_id != self._config.tool_id:
            raise HttpAdapterError("Tool configuration mismatch.")

        self._destination_policy.validate(self._config)

        headers = await self._credential_resolver.resolve_headers(
            tool_id=self._config.tool_id,
        )

        # Prevent credentials or request control from being overridden
        # through the tool's input payload.
        reserved_headers = {
            "host",
            "content-length",
            "transfer-encoding",
            "connection",
            "proxy-authorization",
        }

        if any(name.lower() in reserved_headers for name in headers):
            raise HttpAdapterError("Invalid credential header configuration.")

        method = self._config.method.upper()

        request_kwargs: dict[str, Any] = {
            "headers": dict(headers),
        }

        if method == "GET":
            request_kwargs["params"] = invocation.arguments
        elif method != "DELETE":
            request_kwargs["json"] = invocation.arguments

        try:
            async with self._client.stream(
                method,
                self._config.endpoint,
                **request_kwargs,
            ) as response:
                if response.is_redirect:
                    raise HttpAdapterError("Redirect responses are not permitted.")

                if response.status_code < 200 or response.status_code >= 300:
                    raise HttpAdapterError("External API returned an unsuccessful status.")

                content_length = response.headers.get("content-length")

                if content_length is not None:
                    try:
                        declared_size = int(content_length)
                    except ValueError as exc:
                        raise HttpAdapterError("Invalid external response size.") from exc

                    if declared_size < 0:
                        raise HttpAdapterError("Invalid external response size.")

                    if declared_size > self._config.max_response_bytes:
                        raise HttpAdapterError("External response exceeded the size limit.")

                content = bytearray()

                async for chunk in response.aiter_bytes():
                    content.extend(chunk)

                    if len(content) > self._config.max_response_bytes:
                        raise HttpAdapterError("External response exceeded the size limit.")

                try:
                    decoded = json.loads(content)
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    raise HttpAdapterError("External API returned invalid JSON.") from exc

                if not isinstance(decoded, dict):
                    raise HttpAdapterError("External API response must be a JSON object.")

                return decoded

        except httpx.TimeoutException as exc:
            raise HttpAdapterError("External API request timed out.") from exc

        except httpx.RequestError as exc:
            logger.warning(
                "HTTP tool adapter request failed",
                extra={"tool_id": self._config.tool_id},
            )
            raise HttpAdapterError("External API request failed.") from exc

    async def health_check(self) -> bool:
        try:
            self._destination_policy.validate(self._config)
            return True
        except Exception:
            return False

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()
