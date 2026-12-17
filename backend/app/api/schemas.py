from pydantic import BaseModel

from app.services.storage.base import UploadTarget


class CreateJobRequest(BaseModel):
    filename: str = "video.mp4"
    content_type: str = "video/mp4"


class CreateJobResponse(BaseModel):
    job_id: str
    upload: UploadTarget


class StepInfo(BaseModel):
    key: str
    label: str
