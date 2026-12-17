import logging
import tempfile
from pathlib import Path

from app.models import Cue, FrameRef, Transcript
from app.services.storage.base import StorageService

from .ffmpeg import FFmpeg, FFmpegError
from .planner import plan_frame_times

log = logging.getLogger(__name__)


class FrameExtractor:
    def __init__(self, storage: StorageService, ffmpeg: FFmpeg, max_frames: int = 16):
        self.storage = storage
        self.ffmpeg = ffmpeg
        self.max_frames = max_frames

    def extract(self, job_id: str, video_key: str, transcript: Transcript, cues: list[Cue]) -> list[FrameRef]:
        frames: list[FrameRef] = []
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            video = self.storage.download_to(video_key, tmpdir / "video" / Path(video_key).name)
            duration = self.ffmpeg.probe_duration(video)
            for t, reason in plan_frame_times(transcript, cues, self.max_frames, duration):
                local = tmpdir / f"frame_{t:08.2f}.jpg"
                try:
                    self.ffmpeg.extract_frame(video, t, local)
                except FFmpegError as e:
                    log.warning("Skipping frame: %s", e)
                    continue
                key = f"frames/{job_id}/{t:08.2f}.jpg"
                self.storage.put_file(key, local, "image/jpeg")
                frames.append(FrameRef(timestamp=t, key=key, url=self.storage.url_for(key), reason=reason))
        log.info("Extracted %d frames for job %s", len(frames), job_id)
        return frames
