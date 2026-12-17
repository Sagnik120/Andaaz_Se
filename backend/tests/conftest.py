import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import REPO_ROOT, Settings
from app.core.container import build_container, get_container
from app.services.transcription.parser import parse_transcribe_json

SAMPLE_TRANSCRIPT = REPO_ROOT / "samples" / "gajar_halwa_transcript.json"
SAMPLE_VIDEO = REPO_ROOT / "samples" / "gajar_halwa_sample.mp4"


def make_transcribe_json(sentences: list[tuple[float, str]], word_sec=0.3, gap=0.05) -> dict:
    """Build a tiny Amazon-Transcribe-format document for tests."""
    items = []
    for start, sentence in sentences:
        t = start
        for tok in sentence.split():
            if tok in {".", ",", "?", "।"}:
                items.append({"type": "punctuation", "alternatives": [{"content": tok}]})
                continue
            items.append({"type": "pronunciation", "start_time": str(round(t, 2)), "end_time": str(round(t + word_sec, 2)),
                          "alternatives": [{"content": tok, "confidence": "0.9"}], "language_code": "hi-IN"})
            t += word_sec + gap
    return {"results": {"transcripts": [{"transcript": " ".join(s for _, s in sentences)}], "items": items}}


@pytest.fixture
def transcript_factory():
    return lambda sentences: parse_transcribe_json(make_transcribe_json(sentences))


@pytest.fixture
def sample_transcript():
    return parse_transcribe_json(json.loads(SAMPLE_TRANSCRIPT.read_text(encoding="utf-8")))


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(_env_file=None, data_dir=tmp_path / "data", run_pipeline_inline=True,
                    public_base_url="http://testserver")


@pytest.fixture
def container(settings):
    return build_container(settings)


@pytest.fixture
def client(container):
    from app.main import create_app
    app = create_app()
    app.dependency_overrides[get_container] = lambda: container
    with TestClient(app) as c:
        yield c
