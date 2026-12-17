import json
import logging
import time

import boto3

from app.models import Transcript
from app.services.storage.s3 import S3Storage

from .base import Transcriber
from .parser import parse_transcribe_json

log = logging.getLogger(__name__)


class AwsTranscriber(Transcriber):
    """Runs an Amazon Transcribe batch job on the S3 video and parses word timestamps.
    Uses multi-language identification so Hinglish (hi-IN + en-IN) works."""

    def __init__(self, storage: S3Storage, region: str, languages: list[str],
                 poll_seconds: float = 5.0, timeout_seconds: float = 900.0, client=None, sleep=time.sleep):
        if not isinstance(storage, S3Storage):
            raise ValueError("TRANSCRIBER=aws requires STORAGE_BACKEND=s3")
        self.storage = storage
        self.client = client or boto3.client("transcribe", region_name=region)
        self.languages = languages
        self.poll_seconds = poll_seconds
        self.timeout_seconds = timeout_seconds
        self.sleep = sleep

    def transcribe(self, job_id, video_key) -> Transcript:
        name = f"andaaz-{job_id}"
        output_key = f"transcripts/{job_id}.json"
        params = dict(
            TranscriptionJobName=name,
            Media={"MediaFileUri": self.storage.s3_uri(video_key)},
            OutputBucketName=self.storage.bucket,
            OutputKey=output_key,
        )
        if len(self.languages) > 1:
            params.update(IdentifyMultipleLanguages=True, LanguageOptions=self.languages)
        else:
            params["LanguageCode"] = self.languages[0]
        log.info("Starting Transcribe job %s", name)
        self.client.start_transcription_job(**params)

        waited = 0.0
        while True:
            job = self.client.get_transcription_job(TranscriptionJobName=name)["TranscriptionJob"]
            status = job["TranscriptionJobStatus"]
            if status == "COMPLETED":
                break
            if status == "FAILED":
                raise RuntimeError(f"Transcribe failed: {job.get('FailureReason')}")
            if waited >= self.timeout_seconds:
                raise TimeoutError("Transcribe job timed out")
            self.sleep(self.poll_seconds)
            waited += self.poll_seconds

        data = json.loads(self.storage.get_bytes(output_key))
        return parse_transcribe_json(data)
