import asyncio
from typing import Any
from urllib.parse import quote

from botocore.exceptions import ClientError

from agent_harness.core.config import get_settings
from agent_harness.infrastructure.storage.contracts import ObjectStorage
from agent_harness.infrastructure.storage.s3_client import create_s3_client


class S3ObjectStorage(ObjectStorage):
    def __init__(self) -> None:
        self._settings = get_settings()
        self._client = create_s3_client()
        self._bucket = self._settings.s3_bucket_name

    async def upload(
        self,
        object_key: str,
        content: bytes,
        content_type: str,
        metadata: dict[str, str] | None = None,
    ) -> None:
        if len(content) > self._settings.s3_max_upload_size_bytes:
            raise ValueError("Object exceeds the maximum upload size")

        if not object_key or object_key.startswith("/"):
            raise ValueError("Invalid object key")

        await asyncio.to_thread(
            self._client.put_object,
            Bucket=self._bucket,
            Key=object_key,
            Body=content,
            ContentType=content_type,
            Metadata=metadata or {},
        )

    async def download(self, object_key: str) -> bytes:
        response: dict[str, Any] = await asyncio.to_thread(
            self._client.get_object,
            Bucket=self._bucket,
            Key=object_key,
        )

        body = response["Body"]

        try:
            return await asyncio.to_thread(body.read)
        finally:
            await asyncio.to_thread(body.close)

    async def delete(self, object_key: str) -> None:
        await asyncio.to_thread(
            self._client.delete_object,
            Bucket=self._bucket,
            Key=object_key,
        )

    async def create_download_url(
        self,
        object_key: str,
        expires_in: int | None = None,
    ) -> str:
        expiry = (
            expires_in if expires_in is not None else self._settings.s3_presigned_url_expiry_seconds
        )

        if not 1 <= expiry <= 3600:
            raise ValueError("Presigned URL expiry must be between 1 and 3600 seconds")

        return await asyncio.to_thread(
            self._client.generate_presigned_url,
            "get_object",
            Params={
                "Bucket": self._bucket,
                "Key": object_key,
            },
            ExpiresIn=expiry,
        )

    async def health_check(self) -> bool:
        try:
            await asyncio.to_thread(
                self._client.head_bucket,
                Bucket=self._bucket,
            )
            return True
        except ClientError:
            return False

    async def ensure_bucket_exists(self) -> None:
        try:
            await asyncio.to_thread(
                self._client.head_bucket,
                Bucket=self._bucket,
            )
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code")

            if error_code not in {"404", "NoSuchBucket"}:
                raise

            await asyncio.to_thread(
                self._client.create_bucket,
                Bucket=self._bucket,
            )
