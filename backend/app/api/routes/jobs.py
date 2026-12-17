"""Job lifecycle:
  POST /api/jobs                 -> create job + get upload URL (S3 presigned or local)
  (browser PUTs the video to that URL)
  POST /api/jobs/{id}/start      -> run the pipeline in the background
  GET  /api/jobs/{id}            -> poll status / final recipe
  POST /api/jobs/sample          -> create + start a job on the bundled sample video
"""
import re
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app.api.schemas import CreateJobRequest, CreateJobResponse
from app.core.container import Container, get_container
from app.models import Job, JobStatus, PIPELINE_STEPS
from app.services.repository.base import JobNotFound

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

ALLOWED_TYPES = {"video/mp4", "video/quicktime", "video/webm", "video/x-matroska"}


def _safe_name(filename: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(filename).name)[-80:]
    return name or "video.mp4"


def _with_urls(job: Job, c: Container) -> Job:
    if c.storage.exists(job.video_key):
        job.video_url = c.storage.url_for(job.video_key)
    return job


def _get_or_404(job_id: str, c: Container) -> Job:
    try:
        return c.repo.get(job_id)
    except JobNotFound:
        raise HTTPException(404, "Job not found")


def _start(job: Job, bg: BackgroundTasks, c: Container) -> Job:
    job.status = JobStatus.UPLOADED
    c.repo.save(job)
    if c.settings.run_pipeline_inline:
        return c.pipeline.run(job.job_id)
    bg.add_task(c.pipeline.run, job.job_id)
    return job


@router.get("/steps")
def steps():
    return [s.value for s in PIPELINE_STEPS]


@router.post("", response_model=CreateJobResponse)
def create_job(req: CreateJobRequest, c: Container = Depends(get_container)):
    if req.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported content type {req.content_type}")
    job_id = uuid.uuid4().hex[:12]
    key = f"videos/{job_id}/{_safe_name(req.filename)}"
    job = c.repo.save(Job(job_id=job_id, video_key=key, content_type=req.content_type))
    return CreateJobResponse(job_id=job.job_id, upload=c.storage.create_upload_target(key, req.content_type))


@router.post("/sample", response_model=Job)
def create_sample_job(bg: BackgroundTasks, c: Container = Depends(get_container)):
    sample = c.settings.sample_video_path
    if not sample.exists():
        raise HTTPException(500, f"Sample video missing at {sample}. Run scripts/make_sample_video.py")
    job_id = uuid.uuid4().hex[:12]
    key = f"videos/{job_id}/{sample.name}"
    c.storage.put_file(key, sample, "video/mp4")
    job = c.repo.save(Job(job_id=job_id, video_key=key))
    return _with_urls(_start(job, bg, c), c)


@router.post("/{job_id}/start", response_model=Job)
def start_job(job_id: str, bg: BackgroundTasks, c: Container = Depends(get_container)):
    job = _get_or_404(job_id, c)
    if job.status != JobStatus.PENDING_UPLOAD:
        raise HTTPException(409, f"Job already {job.status.value}")
    if not c.storage.exists(job.video_key):
        raise HTTPException(400, "Video has not been uploaded yet")
    return _with_urls(_start(job, bg, c), c)


@router.get("/{job_id}", response_model=Job)
def get_job(job_id: str, c: Container = Depends(get_container)):
    return _with_urls(_get_or_404(job_id, c), c)
