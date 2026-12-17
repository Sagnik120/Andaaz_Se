from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, jobs, local_files
from app.core.config import get_settings
from app.core.logging import setup_logging


def create_app() -> FastAPI:
    setup_logging()
    settings = get_settings()
    app = FastAPI(title="Andaaz Se API", version="0.1.0",
                  description="Turn a cook's running commentary video into a beginner-friendly recipe.")
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list,
                       allow_methods=["*"], allow_headers=["*"])
    app.include_router(health.router)
    app.include_router(jobs.router)
    app.include_router(local_files.router)
    return app


app = create_app()
