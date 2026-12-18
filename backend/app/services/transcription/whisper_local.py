"""Free, offline speech-to-text with open-source Whisper (faster-whisper).

Alternative to Amazon Transcribe for accounts on the AWS Free plan (Transcribe needs the Paid plan).
The model is downloaded once from Hugging Face (free) and runs on your CPU.
Output is converted to Amazon-Transcribe JSON so it goes through the same parser.
"""
import logging
import tempfile
from functools import lru_cache
from pathlib import Path

from app.models import Transcript
from app.services.storage.base import StorageService

from .base import Transcriber
from .parser import parse_transcribe_json

log = logging.getLogger(__name__)


@lru_cache(maxsize=2)
def _load_model(size: str):
    from faster_whisper import WhisperModel  # optional dependency
    log.info("Loading Whisper model '%s' (first time downloads it)...", size)
    return WhisperModel(size, device="cpu", compute_type="int8")


def whisper_segments_to_transcribe_json(segments, language: str | None) -> dict:
    """Convert faster-whisper segments (with .words) into Amazon Transcribe's JSON shape."""
    items, texts = [], []
    for seg in segments:
        texts.append(seg.text.strip())
        for w in seg.words or []:
            token = w.word.strip()
            if not token:
                continue
            items.append({"type": "pronunciation", "start_time": f"{w.start:.2f}", "end_time": f"{w.end:.2f}",
                          "alternatives": [{"content": token.strip(".,?!।"), "confidence": f"{w.probability:.3f}"}],
                          "language_code": language})
            if token[-1] in ",.?!।":  # Whisper keeps punctuation on words: use it as a clause boundary
                items.append({"type": "punctuation", "alternatives": [{"content": "."}]})
        items.append({"type": "punctuation", "alternatives": [{"content": "."}]})  # segment boundary
    return {"results": {"language_code": language, "transcripts": [{"transcript": " ".join(texts)}], "items": items}}


class WhisperTranscriber(Transcriber):
    def __init__(self, storage: StorageService, model_size: str = "small", language: str | None = "hi",
                 model_loader=_load_model, ffmpeg=None):
        self.storage = storage
        self.ffmpeg = ffmpeg
        self.model_size = model_size
        self.language = language or None   # None = auto-detect
        self.model_loader = model_loader

    def transcribe(self, job_id, video_key) -> Transcript:
        model = self.model_loader(self.model_size)
        with tempfile.TemporaryDirectory() as tmp:
            video = self.storage.download_to(video_key, Path(tmp) / Path(video_key).name)
            audio = self._decode(video)
            segments, info = model.transcribe(audio, language=self.language, word_timestamps=True,
                                              vad_filter=True, beam_size=5)
            segments = list(segments)  # generator -> run now, while the file exists
        lang = getattr(info, "language", None)
        log.info("Whisper: %d segments, language=%s", len(segments), lang)
        return parse_transcribe_json(whisper_segments_to_transcribe_json(segments, lang))

    def _decode(self, video: Path):
        """Decode with our ffmpeg (avoids PyAV version issues) -> numpy float32 array."""
        import numpy as np
        from app.services.frames.ffmpeg import FFmpeg
        pcm = (self.ffmpeg or FFmpeg()).audio_pcm16k(video)
        return np.frombuffer(pcm, dtype=np.float32)
