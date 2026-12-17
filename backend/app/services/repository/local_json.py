import threading
from pathlib import Path

from app.models import Job
from app.models.job import utcnow

from .base import JobNotFound, JobRepository


class LocalJsonRepository(JobRepository):
    """One JSON file per job. Good enough for local dev; swap for DynamoDB on AWS."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _path(self, job_id: str) -> Path:
        if not job_id.replace("-", "").isalnum():
            raise JobNotFound(job_id)
        return self.root / f"{job_id}.json"

    def save(self, job):
        job.updated_at = utcnow()
        with self._lock:
            tmp = self._path(job.job_id).with_suffix(".tmp")
            tmp.write_text(job.model_dump_json(indent=2))
            tmp.replace(self._path(job.job_id))
        return job

    def get(self, job_id):
        p = self._path(job_id)
        if not p.exists():
            raise JobNotFound(job_id)
        return Job.model_validate_json(p.read_text())
