from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class HttpToolConfig:
    tool_id: str
    base_url: str
    allowed_hosts: frozenset[str]

    method: str = "POST"
    path: str = "/"

    connect_timeout_seconds: float = 5.0
    read_timeout_seconds: float = 20.0
    write_timeout_seconds: float = 10.0
    pool_timeout_seconds: float = 5.0

    max_response_bytes: int = 1_048_576

    def __post_init__(self) -> None:
        parsed = urlparse(self.base_url)

        if parsed.scheme != "https":
            raise ValueError("HTTP tool endpoints must use HTTPS.")

        if not parsed.hostname:
            raise ValueError("HTTP tool endpoint requires a hostname.")

        if parsed.username or parsed.password:
            raise ValueError("Credentials must not be embedded in URLs.")

        if parsed.query or parsed.fragment:
            raise ValueError("Base URLs must not contain query strings or fragments.")

        if parsed.hostname.lower() not in {host.lower() for host in self.allowed_hosts}:
            raise ValueError("Base URL host is not allowlisted.")

        if self.method.upper() not in {
            "GET",
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
        }:
            raise ValueError("Unsupported HTTP method.")

        if not self.path.startswith("/"):
            raise ValueError("HTTP path must be absolute.")

        if self.path.startswith("//"):
            raise ValueError("Protocol-relative paths are not permitted.")

        if "://" in self.path:
            raise ValueError("Absolute URLs are not permitted as paths.")

        if (
            min(
                self.connect_timeout_seconds,
                self.read_timeout_seconds,
                self.write_timeout_seconds,
                self.pool_timeout_seconds,
                self.max_response_bytes,
            )
            <= 0
        ):
            raise ValueError("HTTP adapter limits must be positive.")

    @property
    def endpoint(self) -> str:
        return f"{self.base_url.rstrip('/')}/{self.path.lstrip('/')}"
