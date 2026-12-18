"""Thin FFmpeg wrapper. Uses $FFMPEG_BINARY, system ffmpeg, or the imageio-ffmpeg bundled binary."""
import re
import shutil
import subprocess
from pathlib import Path


class FFmpegError(RuntimeError):
    pass


def resolve_ffmpeg(explicit: str | None = None) -> str:
    if explicit:
        return explicit
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:  # pragma: no cover
        raise FFmpegError("ffmpeg not found. Install it (brew install ffmpeg) or `pip install imageio-ffmpeg`.") from e


class FFmpeg:
    def __init__(self, binary: str | None = None):
        self.bin = resolve_ffmpeg(binary)

    def _run(self, args: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
        proc = subprocess.run([self.bin, "-hide_banner", *args], capture_output=True, text=True, timeout=timeout)
        return proc

    def probe_duration(self, video: Path) -> float | None:
        """ffmpeg -i prints 'Duration: 00:00:42.00' to stderr (no ffprobe needed)."""
        proc = self._run(["-i", str(video)])
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
        if not m:
            return None
        h, mnt, s = m.groups()
        return int(h) * 3600 + int(mnt) * 60 + float(s)

    def extract_frame(self, video: Path, timestamp: float, out: Path, width: int = 640) -> Path:
        out.parent.mkdir(parents=True, exist_ok=True)
        proc = self._run([
            "-y", "-ss", f"{max(0.0, timestamp):.2f}", "-i", str(video),
            "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "4", str(out),
        ])
        if proc.returncode != 0 or not out.exists():
            raise FFmpegError(f"Frame extraction failed at {timestamp}s: {proc.stderr[-400:]}")
        return out

    def audio_pcm16k(self, video: Path) -> bytes:
        """Decode the audio track to 16 kHz mono float32 PCM (what Whisper expects)."""
        proc = subprocess.run([self.bin, "-hide_banner", "-loglevel", "error", "-i", str(video),
                               "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                              capture_output=True, timeout=600)
        if proc.returncode != 0:
            raise FFmpegError(f"Audio decode failed: {proc.stderr.decode(errors='ignore')[-400:]}")
        return proc.stdout
