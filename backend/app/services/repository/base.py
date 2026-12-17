from abc import ABC, abstractmethod

from app.models import Job


class JobNotFound(KeyError):
    pass


class JobRepository(ABC):
    @abstractmethod
    def save(self, job: Job) -> Job: ...

    @abstractmethod
    def get(self, job_id: str) -> Job:
        """Raise JobNotFound if missing."""
