"""The 4-stage assembly line: transcribe -> detect cues -> extract frames -> build recipe."""
import logging

from app.models import Job, JobStatus
from app.services.cues.detector import detect_cues
from app.services.frames.extractor import FrameExtractor
from app.services.recipe.base import RecipeEngine
from app.services.repository.base import JobRepository
from app.services.transcription.base import Transcriber

log = logging.getLogger(__name__)


class Pipeline:
    def __init__(self, repo: JobRepository, transcriber: Transcriber,
                 frames: FrameExtractor, engine: RecipeEngine):
        self.repo = repo
        self.transcriber = transcriber
        self.frames = frames
        self.engine = engine

    def _set(self, job: Job, status: JobStatus) -> Job:
        job.status = status
        log.info("job %s -> %s", job.job_id, status.value)
        return self.repo.save(job)

    def run(self, job_id: str) -> Job:
        job = self.repo.get(job_id)
        try:
            self._set(job, JobStatus.TRANSCRIBING)
            transcript = self.transcriber.transcribe(job.job_id, job.video_key)
            job.transcript_text = transcript.full_text
            cues = detect_cues(transcript)

            self._set(job, JobStatus.EXTRACTING_FRAMES)
            frames = self.frames.extract(job.job_id, job.video_key, transcript, cues)

            self._set(job, JobStatus.BUILDING_RECIPE)
            job.recipe = self.engine.build(transcript, cues, frames)
            return self._set(job, JobStatus.DONE)
        except Exception as e:
            log.exception("Pipeline failed for job %s", job_id)
            job.error = f"{type(e).__name__}: {e}"
            return self._set(job, JobStatus.FAILED)
