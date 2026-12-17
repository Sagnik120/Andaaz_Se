"""Local-mode only: emulates S3 presigned PUT (/uploads) and public GET (/files)."""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse

from app.core.container import Container, get_container
from app.services.storage.local import LocalStorage

router = APIRouter(tags=["local-storage"])
MAX_UPLOAD_BYTES = 500 * 1024 * 1024


def _local(c: Container) -> LocalStorage:
    if not isinstance(c.storage, LocalStorage):
        raise HTTPException(404, "Not available when STORAGE_BACKEND=s3")
    return c.storage


@router.put("/uploads/{key:path}")
async def upload(key: str, request: Request, c: Container = Depends(get_container)):
    storage = _local(c)
    if not key.startswith("videos/"):
        raise HTTPException(400, "Invalid upload key")
    try:
        path = storage.path_for(key)
    except ValueError:
        raise HTTPException(400, "Invalid key")
    path.parent.mkdir(parents=True, exist_ok=True)
    size = 0
    with path.open("wb") as f:
        async for chunk in request.stream():
            size += len(chunk)
            if size > MAX_UPLOAD_BYTES:
                f.close(); path.unlink(missing_ok=True)
                raise HTTPException(413, "File too large")
            f.write(chunk)
    return {"ok": True, "key": key, "bytes": size}


@router.get("/files/{key:path}")
def get_file(key: str, c: Container = Depends(get_container)):
    storage = _local(c)
    try:
        path = storage.path_for(key)
    except ValueError:
        raise HTTPException(400, "Invalid key")
    if not path.is_file():
        raise HTTPException(404, "Not found")
    return FileResponse(path)  # supports Range requests -> video seeking works
