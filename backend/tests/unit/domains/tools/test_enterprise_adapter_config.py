
from uuid import uuid4

import pytest
from pydantic import ValidationError

from agent_harness.domains.tools.adapters.enterprise.config import (
    EnterpriseAuthType,
    EnterpriseConnectionConfig,
    EnterpriseHttpMethod,
    EnterpriseOperationConfig,
)


def make_config(**overrides):
    values = {
        "connection_id": "servicenow-main",
        "tenant_id": uuid4(),
        "provider_type": "servicenow",
        "base_url": "https://example.enterprise.com/api",
        "allowed_hosts": frozenset({"example.enterprise.com"}),
    }
    values.update(overrides)
    return EnterpriseConnectionConfig(**values)


def test_accepts_trusted_https_connection():
    config = make_config()

    assert config.base_url == "https://example.enterprise.com/api"
    assert config.verify_tls is True
    assert config.allow_redirects is False


def test_rejects_http_endpoint():
    with pytest.raises(ValidationError):
        make_config(base_url="http://example.enterprise.com/api")


def test_rejects_non_allowlisted_host():
    with pytest.raises(ValidationError):
        make_config(
            base_url="https://untrusted.example.com/api",
        )


def test_rejects_embedded_credentials():
    with pytest.raises(ValidationError):
        make_config(
            base_url="https://user:password@example.enterprise.com/api",
        )


def test_authenticated_connection_requires_credential_reference():
    with pytest.raises(ValidationError):
        make_config(auth_type=EnterpriseAuthType.BEARER)


def test_authenticated_connection_accepts_credential_reference():
    config = make_config(
        auth_type=EnterpriseAuthType.BEARER,
        credential_reference="secret://tenant/servicenow",
    )

    assert config.credential_reference == "secret://tenant/servicenow"


def test_operation_path_must_be_relative():
    with pytest.raises(ValidationError):
        EnterpriseOperationConfig(
            operation_id="ticket.get",
            method=EnterpriseHttpMethod.GET,
            path_template="https://untrusted.example.com/tickets",
            input_schema={"type": "object"},
            output_schema={"type": "object"},
        )


def test_operation_rejects_path_traversal():
    with pytest.raises(ValidationError):
        EnterpriseOperationConfig(
            operation_id="ticket.get",
            method=EnterpriseHttpMethod.GET,
            path_template="tickets/../admin",
            input_schema={"type": "object"},
            output_schema={"type": "object"},
        )


def test_operation_accepts_relative_path():
    operation = EnterpriseOperationConfig(
        operation_id="ticket.get",
        method=EnterpriseHttpMethod.GET,
        path_template="tickets/{ticket_id}",
        input_schema={"type": "object"},
        output_schema={"type": "object"},
    )

    assert operation.operation_id == "ticket.get"

