import shutil
from pathlib import Path

from .base import StorageService, UploadTarget


class LocalStorage(StorageService):
    """Stores files on disk under <data_dir>/storage. Served by FastAPI at /files/<key>."""

    def __init__(self, root: Path, public_base_url: str):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.base = public_base_url.rstrip("/")

    def path_for(self, key: str) -> Path:
        p = (self.root / key).resolve()
        if self.root.resolve() not in p.parents and p != self.root.resolve():
            raise ValueError(f"Invalid storage key: {key}")
        return p

    def create_upload_target(self, key: str, content_type: str) -> UploadTarget:
        return UploadTarget(url=f"{self.base}/uploads/{key}", headers={"Content-Type": content_type})

    def put_bytes(self, key, data, content_type="application/octet-stream"):
        p = self.path_for(key)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def put_file(self, key, path, content_type="application/octet-stream"):
        p = self.path_for(key)
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, p)

    def get_bytes(self, key):
        return self.path_for(key).read_bytes()

    def download_to(self, key, dest):
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.path_for(key), dest)
        return dest

    def exists(self, key):
        return self.path_for(key).is_file()

    def url_for(self, key):
        return f"{self.base}/files/{key}"
