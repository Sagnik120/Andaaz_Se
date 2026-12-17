import pytest

from app.models import Job, JobStatus
from app.services.repository.base import JobNotFound
from app.services.repository.local_json import LocalJsonRepository
from app.services.storage.local import LocalStorage


def test_local_storage_roundtrip(tmp_path):
    s = LocalStorage(tmp_path, "http://x")
    s.put_bytes("frames/j/1.jpg", b"img")
    assert s.exists("frames/j/1.jpg") and s.get_bytes("frames/j/1.jpg") == b"img"
    assert s.url_for("frames/j/1.jpg") == "http://x/files/frames/j/1.jpg"
    assert s.create_upload_target("videos/j/v.mp4", "video/mp4").url == "http://x/uploads/videos/j/v.mp4"


def test_local_storage_blocks_path_traversal(tmp_path):
    with pytest.raises(ValueError):
        LocalStorage(tmp_path / "root", "http://x").path_for("../../etc/passwd")


def test_local_repo(tmp_path):
    repo = LocalJsonRepository(tmp_path)
    job = repo.save(Job(job_id="abc", video_key="videos/abc/v.mp4"))
    job.status = JobStatus.DONE
    repo.save(job)
    assert repo.get("abc").status == JobStatus.DONE
    with pytest.raises(JobNotFound):
        repo.get("missing")
    with pytest.raises(JobNotFound):
        repo.get("../hack")
