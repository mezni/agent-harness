from __future__ import annotations

from typing import Protocol
from urllib.parse import urlparse

from agent_harness.domains.tools.adapters.http.config import (
    HttpToolConfig,
)


class DestinationPolicy(Protocol):
    def validate(self, config: HttpToolConfig) -> None: ...


class AllowlistedDestinationPolicy:
    """Validates destinations against trusted static configuration."""

    def validate(self, config: HttpToolConfig) -> None:
        parsed = urlparse(config.endpoint)

        if parsed.scheme != "https":
            raise ValueError("HTTPS is required.")

        hostname = parsed.hostname

        if not hostname:
            raise ValueError("Destination hostname is missing.")

        allowed = {host.lower() for host in config.allowed_hosts}

        if hostname.lower() not in allowed:
            raise ValueError("Destination is not allowlisted.")
