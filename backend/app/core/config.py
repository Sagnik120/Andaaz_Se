"""Application settings, loaded from environment variables / .env."""
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    storage_backend: Literal["local", "s3"] = "local"
    transcriber: Literal["mock", "aws", "whisper"] = "mock"
    recipe_engine: Literal["rules", "strands"] = "rules"
    repository: Literal["local", "dynamodb"] = "local"

    data_dir: Path = BACKEND_ROOT / "data"
    public_base_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"
    mock_transcript_path: Path = REPO_ROOT / "samples" / "gajar_halwa_transcript.json"
    sample_video_path: Path = REPO_ROOT / "samples" / "gajar_halwa_sample.mp4"
    ffmpeg_binary: str | None = None
    max_frames: int = 24
    run_pipeline_inline: bool = False  # tests: run synchronously instead of background

    aws_region: str = "ap-south-1"
    s3_bucket: str = ""
    dynamodb_table: str = "andaaz-se-jobs"
    transcribe_languages: str = "hi-IN,en-IN"
    transcribe_poll_seconds: float = 5.0
    transcribe_timeout_seconds: float = 900.0
    whisper_model: str = "small"       # tiny | base | small | medium (bigger = better Hindi, slower)
    whisper_language: str = "hi"       # "hi" for Hindi/Hinglish, "" = auto-detect
    bedrock_model_id: str = "apac.amazon.nova-lite-v1:0"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def transcribe_language_list(self) -> list[str]:
        return [l.strip() for l in self.transcribe_languages.split(",") if l.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
