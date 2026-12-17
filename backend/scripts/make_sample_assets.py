"""Generate the offline demo assets (no network, no AWS):

  samples/gajar_halwa_transcript.json  - Amazon-Transcribe-format transcript (Hinglish)
  samples/gajar_halwa_sample.mp4       - synthetic 62s video whose colour changes like halwa cooking

Replace the mp4 with a REAL recording of your dadi for the demo; with TRANSCRIBER=aws the
transcript will then come from Amazon Transcribe instead of this fixture.

Usage:  python scripts/make_sample_assets.py
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.frames.ffmpeg import resolve_ffmpeg  # noqa: E402

SAMPLES = Path(__file__).resolve().parents[2] / "samples"

SCRIPT: list[tuple[float, str]] = [
    (0.5, "Aaj hum gajar ka halwa banayenge ."),
    (3.5, "Ek kilo gajar ko dho ke chheel lo aur kaddukas kar lo ."),
    (9.0, "Kadhai mein do chammach ghee daalo ."),
    (13.0, "Ab gajar daal do aur bhuno ."),
    (17.0, "Das minute tak chalate raho jab tak rang thoda gehra na ho jaye , aisa dikhna chahiye ."),
    (25.0, "Ab ek litre doodh daalo ."),
    (29.0, "Doodh ko ubalne do aur pakne do jab tak gaadha na ho jaye ."),
    (36.0, "Bees minute lagenge , beech beech mein chalate raho ."),
    (41.0, "Ab cheeni daalo , andaaz se , thoda sa ."),
    (46.0, "Thodi si elaichi bhi daal do , khushboo aayegi ."),
    (51.0, "Ab thoda sa ghee aur daalo , itna , aur bhuno jab tak ghee chhodne lage ."),
    (57.5, "Upar se kaju badam se sajao . Halwa tayyar hai ."),
]
WORD_SEC, GAP_SEC = 0.32, 0.06

# (colour, seconds): raw orange carrots -> roasted -> milky -> reduced deep red -> garnished
SCENES = [("0xF57C00", 13), ("0xE65100", 12), ("0xF0A060", 16), ("0xB33A1A", 16), ("0x8B2E16", 5)]


def build_transcript() -> dict:
    items, sentences = [], []
    for start, sentence in SCRIPT:
        t = start
        sentences.append(sentence.replace(" .", ".").replace(" ,", ","))
        for tok in sentence.split():
            if tok in {".", ","}:
                items.append({"type": "punctuation", "alternatives": [{"content": tok, "confidence": "0.0"}]})
                continue
            items.append({"type": "pronunciation", "start_time": f"{t:.2f}", "end_time": f"{t + WORD_SEC:.2f}",
                          "alternatives": [{"content": tok, "confidence": "0.95"}], "language_code": "hi-IN"})
            t += WORD_SEC + GAP_SEC
    return {"jobName": "sample-gajar-halwa", "status": "COMPLETED",
            "results": {"language_code": "hi-IN", "transcripts": [{"transcript": " ".join(sentences)}],
                        "items": items}}


def build_video(out: Path) -> None:
    ff = resolve_ffmpeg()
    args = [ff, "-y", "-hide_banner", "-loglevel", "error"]
    for colour, dur in SCENES:
        args += ["-f", "lavfi", "-i", f"color=c={colour}:s=640x360:r=24:d={dur}"]
    total = sum(d for _, d in SCENES)
    args += ["-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=16000:duration={total}"]
    n = len(SCENES)
    concat = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0,noise=alls=6[v]"
    args += ["-filter_complex", concat, "-map", "[v]", "-map", f"{n}:a",
             "-c:v", "libx264", "-crf", "32", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out)]
    subprocess.run(args, check=True)


if __name__ == "__main__":
    SAMPLES.mkdir(exist_ok=True)
    (SAMPLES / "gajar_halwa_transcript.json").write_text(
        json.dumps(build_transcript(), indent=1, ensure_ascii=False), encoding="utf-8")
    build_video(SAMPLES / "gajar_halwa_sample.mp4")
    print("Wrote sample assets to", SAMPLES)
