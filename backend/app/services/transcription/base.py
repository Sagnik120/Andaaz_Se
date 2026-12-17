from abc import ABC, abstractmethod

from app.models import Transcript


class Transcriber(ABC):
    @abstractmethod
    def transcribe(self, job_id: str, video_key: str) -> Transcript: ...
