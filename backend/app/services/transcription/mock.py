import json
import logging
from pathlib import Path

from app.models import Transcript

from .base import Transcriber
from .parser import parse_transcribe_json

log = logging.getLogger(__name__)


class MockTranscriber(Transcriber):
    """Returns a canned Amazon-Transcribe-format transcript (free, offline).
    Every video gets the same sample transcript -> use TRANSCRIBER=aws for real audio."""

    def __init__(self, fixture_path: Path):
        self.fixture_path = Path(fixture_path)

    def transcribe(self, job_id, video_key) -> Transcript:
        log.info("MockTranscriber: using fixture %s for job %s", self.fixture_path, job_id)
        return parse_transcribe_json(json.loads(self.fixture_path.read_text(encoding="utf-8")))
