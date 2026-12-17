"""Runs the real pipeline: mock transcript + REAL ffmpeg frame extraction + rule engine."""
import pytest

from app.models import Job, JobStatus
from app.services.frames.ffmpeg import FFmpeg
from tests.conftest import SAMPLE_VIDEO

pytestmark = pytest.mark.integration


def test_ffmpeg_probe_and_extract(tmp_path):
    ff = FFmpeg()
    assert 55 < ff.probe_duration(SAMPLE_VIDEO) < 70
    out = ff.extract_frame(SAMPLE_VIDEO, 20.0, tmp_path / "f.jpg")
    assert out.read_bytes()[:2] == b"\xff\xd8"  # JPEG magic


def test_pipeline_end_to_end(container):
    c = container
    c.storage.put_file("videos/e2e/v.mp4", SAMPLE_VIDEO, "video/mp4")
    c.repo.save(Job(job_id="e2e", video_key="videos/e2e/v.mp4"))
    job = c.pipeline.run("e2e")
    assert job.status == JobStatus.DONE, job.error
    r = job.recipe
    assert r.title == "Gajar ka Halwa" and len(r.ingredients) >= 5
    assert all(s.frame_url for s in r.steps)
    first = r.steps[0].frame_url.split("/files/")[1]
    assert c.storage.exists(first)


def test_pipeline_marks_failure(container):
    container.repo.save(Job(job_id="bad", video_key="videos/bad/missing.mp4"))
    job = container.pipeline.run("bad")
    assert job.status == JobStatus.FAILED and job.error
