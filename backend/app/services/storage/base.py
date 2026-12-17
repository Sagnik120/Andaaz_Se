from abc import ABC, abstractmethod
from pathlib import Path

from pydantic import BaseModel


class UploadTarget(BaseModel):
    """Where/how the browser should upload a file (S3 presigned PUT or local PUT)."""
    url: str
    method: str = "PUT"
    headers: dict[str, str] = {}


class StorageService(ABC):
    @abstractmethod
    def create_upload_target(self, key: str, content_type: str) -> UploadTarget: ...

    @abstractmethod
    def put_bytes(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> None: ...

    @abstractmethod
    def put_file(self, key: str, path: Path, content_type: str = "application/octet-stream") -> None: ...

    @abstractmethod
    def get_bytes(self, key: str) -> bytes: ...

    @abstractmethod
    def download_to(self, key: str, dest: Path) -> Path: ...

    @abstractmethod
    def exists(self, key: str) -> bool: ...

    @abstractmethod
    def url_for(self, key: str) -> str:
        """A URL the browser can GET (public local URL or presigned S3 URL)."""
