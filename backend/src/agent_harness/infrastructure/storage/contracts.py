from typing import Protocol


class ObjectStorage(Protocol):
    async def upload(
        self,
        object_key: str,
        content: bytes,
        content_type: str,
        metadata: dict[str, str] | None = None,
    ) -> None: ...

    async def download(self, object_key: str) -> bytes: ...

    async def delete(self, object_key: str) -> None: ...

    async def create_download_url(
        self,
        object_key: str,
        expires_in: int | None = None,
    ) -> str: ...

    async def health_check(self) -> bool: ...
