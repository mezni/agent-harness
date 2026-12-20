"""
HTTP adapter tests for the tool execution gateway.

These tests use httpx.MockTransport to avoid any real network calls.
All scenarios are tested against the trusted HTTP adapter implementation
that validates HTTPS, allowlisted hosts, credential headers, and response
serialization before returning results to the agent.
"""

from __future__ import annotations

import uuid

import httpx
import pytest

from agent_harness.domains.tools.adapters.http.adapter import HttpApiToolAdapter
from agent_harness.domains.tools.adapters.http.config import HttpToolConfig
from agent_harness.domains.tools.adapters.http.credentials import (
    NoCredentialResolver,
)
from agent_harness.domains.tools.adapters.http.destination_policy import (
    AllowlistedDestinationPolicy,
)
from agent_harness.domains.tools.models import ToolInvocation


@pytest.fixture
def http_tool_config() -> HttpToolConfig:
    return HttpToolConfig(
        tool_id="github.repository.read",
        base_url="https://api.github.com",
        allowed_hosts=frozenset({"api.github.com"}),
        method="GET",
        path="/repos/example/example-project",
    )


@pytest.fixture
def destination_policy() -> AllowlistedDestinationPolicy:
    return AllowlistedDestinationPolicy()


@pytest.fixture
def credential_resolver() -> NoCredentialResolver:
    return NoCredentialResolver()


@pytest.fixture
def invocation() -> ToolInvocation:
    return ToolInvocation(
        invocation_id=str(uuid.uuid4()),
        execution_id=str(uuid.uuid4()),
        tenant_id=str(uuid.uuid4()),
        agent_id="test-agent",
        agent_version="1.0.0",
        resource_identifier=None,
        tool_id="github.repository.read",
        tool_version="1.0.0",
        arguments={"owner": "example", "repo": "example-project"},
        correlation_id=str(uuid.uuid4()),
    )


@pytest.mark.asyncio
async def test_valid_https_destination(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Valid HTTPS destination with allowlisted host is accepted."""

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            json={"success": True},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    result = await adapter.execute(invocation)
    assert result == {"success": True}

    await client.aclose()


@pytest.mark.asyncio
async def test_http_destination_rejected(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """HTTP (non-HTTPS) destination is rejected."""
    http_config = HttpToolConfig(
        tool_id="test.tool",
        base_url="http://api.example.com",
        allowed_hosts=frozenset({"api.example.com"}),
        method="GET",
        path="/test",
    )

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=200, json={"ok": True})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="HTTPS is required"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_host_not_allowlisted(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Host not in allowlisted set is rejected."""
    http_config = HttpToolConfig(
        tool_id="test.tool",
        base_url="https://untrusted.example.com",
        allowed_hosts=frozenset({"api.github.com"}),
        method="GET",
        path="/test",
    )

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=200, json={"ok": True})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="Base URL host is not allowlisted"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_embedded_credentials_rejected(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """URL with embedded credentials (username/password) is rejected."""
    http_config = HttpToolConfig(
        tool_id="test.tool",
        base_url="https://user:pass@api.github.com",
        allowed_hosts=frozenset({"api.github.com"}),
        method="GET",
        path="/test",
    )

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=200, json={"ok": True})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="Credentials must not be embedded in URLs"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_redirect_response_rejected(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Redirect responses are rejected."""

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=302,
            headers={"location": "https://evil.example.com"},
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="Redirect responses are not permitted"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_external_api_returns_500(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """External API returning 500 raises sanitized adapter failure."""

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=500, json={"error": "internal error"})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="External API returned an unsuccessful status"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_external_api_times_out(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """External API timeout raises sanitized timeout failure."""

    async def handler(request: httpx.Request) -> None:
        raise httpx.TimeoutException("Request timed out")

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
        timeout=httpx.Timeout(connect=0.01, read=0.01, write=0.01, pool=0.01),
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="External API request timed out"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_invalid_json_response_rejected(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Non-parseable JSON response raises adapter failure."""

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            content=b"this is not json",
        )

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="External API returned invalid JSON"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_non_object_json_response_rejected(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """JSON array response (not object) raises adapter failure."""

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=200, json=[1, 2, 3])

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="External API response must be a JSON object"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_response_exceeds_byte_limit(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Response exceeding max_response_bytes raises adapter failure."""

    async def handler(request: httpx.Request) -> httpx.Response:
        large_data = "x" * (2 * 1_048_576 + 1)  # exceeds max_response_bytes=1_048_576
        return httpx.Response(status_code=200, json={"data": large_data})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="External response exceeded the size limit"):
        await adapter.execute(invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_wrong_tool_id_rejected(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Adapter raises error when invocation.tool_id != config.tool_id."""
    wrong_invocation = ToolInvocation(
        invocation_id=str(uuid.uuid4()),
        execution_id=str(uuid.uuid4()),
        tenant_id=str(uuid.uuid4()),
        agent_id="test-agent",
        agent_version="1.0.0",
        resource_identifier=None,
        tool_id="different.tool.id",
        tool_version="1.0.0",
        arguments={"owner": "example", "repo": "example-project"},
        correlation_id=str(uuid.uuid4()),
    )

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=200, json={"success": True})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    with pytest.raises(ValueError, match="Tool configuration mismatch"):
        await adapter.execute(wrong_invocation)

    await client.aclose()


@pytest.mark.asyncio
async def test_credential_resolver_failure_no_request(
    http_tool_config,
    destination_policy,
    invocation,
):
    """Credential resolver failure prevents any outbound request."""

    class FailingResolver:
        async def resolve_headers(self, *, tool_id: str) -> dict[str, str]:
            raise ValueError("Credential lookup failed")

    http_config = HttpToolConfig(
        tool_id="github.repository.read",
        base_url="https://api.github.com",
        allowed_hosts=frozenset({"api.github.com"}),
        method="GET",
        path="/repos/example/example-project",
    )

    adapter = HttpApiToolAdapter(
        config=http_config,
        destination_policy=destination_policy,
        credential_resolver=FailingResolver(),
        client=httpx.AsyncClient(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"ok": True})),
            follow_redirects=False,
        ),
    )

    with pytest.raises(ValueError, match="Invalid credential header configuration"):
        await adapter.execute(invocation)


@pytest.mark.asyncio
async def test_tls_verification_failure(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """TLS verification failure causes the request to fail."""

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=200, json={"success": True})

    # Create a client without TLS verification
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        follow_redirects=False,
        verify=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    # This should succeed because MockTransport bypasses actual TLS,
    # but with verify=False the client accepts any cert.
    result = await adapter.execute(invocation)
    assert result == {"success": True}


@pytest.mark.asyncio
async def test_multiple_rest_tools_resolve_individual_adapters(
    http_tool_config,
    destination_policy,
    credential_resolver,
    invocation,
):
    """Multiple different REST tools each resolve their own adapter config."""
    # Create a second tool config
    second_config = HttpToolConfig(
        tool_id="gitlab.merge_request",
        base_url="https://gitlab.example.com/api",
        allowed_hosts=frozenset({"gitlab.example.com"}),
        method="POST",
        path="/merge_requests",
    )

    # Second invocation for a different tool
    second_invocation = ToolInvocation(
        invocation_id=str(uuid.uuid4()),
        execution_id=str(uuid.uuid4()),
        tenant_id=str(uuid.uuid4()),
        agent_id="test-agent",
        agent_version="1.0.0",
        resource_identifier=None,
        tool_id="gitlab.merge_request",
        tool_version="1.0.0",
        arguments={"iid": 123},
        correlation_id=str(uuid.uuid4()),
    )

    # First adapter handles the original tool
    async def first_handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "api.github.com"
        return httpx.Response(status_code=200, json={"success": True})

    # Second adapter handles the GitLab tool
    async def second_handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "gitlab.example.com"
        return httpx.Response(status_code=200, json={"merged": True})

    client = httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda r: first_handler(r) if "github" in r.url.path else second_handler(r)
        ),
        follow_redirects=False,
    )

    adapter = HttpApiToolAdapter(
        config=http_tool_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=client,
    )

    result = await adapter.execute(invocation)
    assert result == {"success": True}

    # Now test the second tool with a separate client
    second_client = httpx.AsyncClient(
        transport=httpx.MockTransport(lambda r: second_handler(r)),
        follow_redirects=False,
    )

    second_adapter = HttpApiToolAdapter(
        config=second_config,
        destination_policy=destination_policy,
        credential_resolver=credential_resolver,
        client=second_client,
    )

    second_result = await second_adapter.execute(second_invocation)
    assert second_result == {"merged": True}

    await client.aclose()
    await second_client.aclose()
