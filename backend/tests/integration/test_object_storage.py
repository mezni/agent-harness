from uuid import uuid4

import pytest

from agent_harness.infrastructure.storage.s3_storage import S3ObjectStorage


@pytest.mark.integration
@pytest.mark.asyncio
async def test_object_storage_upload_download_delete() -> None:
    storage = S3ObjectStorage()

    object_key = f"integration-tests/{uuid4()}.txt"
    content = b"Agent Harness storage integration test"

    try:
        await storage.upload(
            object_key=object_key,
            content=content,
            content_type="text/plain",
            metadata={"purpose": "integration-test"},
        )

        downloaded = await storage.download(object_key)

        assert downloaded == content

    finally:
        await storage.delete(object_key)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_presigned_download_url() -> None:
    storage = S3ObjectStorage()

    object_key = f"integration-tests/{uuid4()}.txt"

    try:
        await storage.upload(
            object_key=object_key,
            content=b"Presigned URL test",
            content_type="text/plain",
        )

        url = await storage.create_download_url(object_key)

        assert url.startswith("http")
        assert "agent-harness-artifacts" in url

    finally:
        await storage.delete(object_key)
