"""Wires concrete implementations based on Settings (simple dependency injection)."""
from dataclasses import dataclass
from functools import lru_cache

from app.core.config import Settings, get_settings
from app.pipeline.orchestrator import Pipeline
from app.services.frames.extractor import FrameExtractor
from app.services.frames.ffmpeg import FFmpeg
from app.services.recipe.base import RecipeEngine
from app.services.recipe.rule_based import RuleBasedRecipeEngine
from app.services.repository.base import JobRepository
from app.services.storage.base import StorageService
from app.services.transcription.base import Transcriber


@dataclass
class Container:
    settings: Settings
    storage: StorageService
    repo: JobRepository
    transcriber: Transcriber
    engine: RecipeEngine
    pipeline: Pipeline


def build_container(s: Settings) -> Container:
    if s.storage_backend == "s3":
        from app.services.storage.s3 import S3Storage
        storage: StorageService = S3Storage(s.s3_bucket, s.aws_region)
    else:
        from app.services.storage.local import LocalStorage
        storage = LocalStorage(s.data_dir / "storage", s.public_base_url)

    if s.repository == "dynamodb":
        from app.services.repository.dynamodb import DynamoDBRepository
        repo: JobRepository = DynamoDBRepository(s.dynamodb_table, s.aws_region)
    else:
        from app.services.repository.local_json import LocalJsonRepository
        repo = LocalJsonRepository(s.data_dir / "jobs")

    if s.transcriber == "aws":
        from app.services.transcription.aws_transcribe import AwsTranscriber
        transcriber: Transcriber = AwsTranscriber(storage, s.aws_region, s.transcribe_language_list,
                                                  s.transcribe_poll_seconds, s.transcribe_timeout_seconds)
    elif s.transcriber == "whisper":
        from app.services.transcription.whisper_local import WhisperTranscriber
        transcriber = WhisperTranscriber(storage, s.whisper_model, s.whisper_language)
    else:
        from app.services.transcription.mock import MockTranscriber
        transcriber = MockTranscriber(s.mock_transcript_path)

    if s.recipe_engine == "strands":
        from app.services.recipe.strands_agent import StrandsRecipeEngine
        engine: RecipeEngine = StrandsRecipeEngine(storage, s.bedrock_model_id, s.aws_region)
    else:
        engine = RuleBasedRecipeEngine()

    frames = FrameExtractor(storage, FFmpeg(s.ffmpeg_binary), s.max_frames)
    return Container(s, storage, repo, transcriber, engine, Pipeline(repo, transcriber, frames, engine))


@lru_cache
def get_container() -> Container:
    return build_container(get_settings())
