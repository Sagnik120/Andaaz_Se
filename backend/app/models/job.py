from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field

from .recipe import Recipe


class JobStatus(str, Enum):
    PENDING_UPLOAD = "PENDING_UPLOAD"
    UPLOADED = "UPLOADED"
    TRANSCRIBING = "TRANSCRIBING"
    EXTRACTING_FRAMES = "EXTRACTING_FRAMES"
    BUILDING_RECIPE = "BUILDING_RECIPE"
    DONE = "DONE"
    FAILED = "FAILED"


# Ordered steps shown in the UI progress tracker.
PIPELINE_STEPS: list[JobStatus] = [
    JobStatus.UPLOADED,
    JobStatus.TRANSCRIBING,
    JobStatus.EXTRACTING_FRAMES,
    JobStatus.BUILDING_RECIPE,
    JobStatus.DONE,
]


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class Job(BaseModel):
    job_id: str
    status: JobStatus = JobStatus.PENDING_UPLOAD
    video_key: str
    video_url: str | None = None
    content_type: str = "video/mp4"
    created_at: str = Field(default_factory=utcnow)
    updated_at: str = Field(default_factory=utcnow)
    error: str | None = None
    transcript_text: str | None = None
    recipe: Recipe | None = None
