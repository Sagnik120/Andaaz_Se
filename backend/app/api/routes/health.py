from fastapi import APIRouter, Depends

from app.core.container import Container, get_container

router = APIRouter(tags=["health"])


@router.get("/health")
def health(c: Container = Depends(get_container)):
    s = c.settings
    return {"status": "ok", "storage": s.storage_backend, "transcriber": s.transcriber,
            "recipe_engine": s.recipe_engine, "repository": s.repository}
