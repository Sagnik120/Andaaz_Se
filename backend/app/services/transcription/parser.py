"""Parse Amazon Transcribe output JSON into our Transcript model.

Transcribe `results.items` look like:
  {"type": "pronunciation", "start_time": "1.2", "end_time": "1.5",
   "alternatives": [{"content": "ghee", "confidence": "0.98"}], "language_code": "hi-IN"}
  {"type": "punctuation", "alternatives": [{"content": "."}]}
"""
from app.models import Segment, Transcript, Word

SENTENCE_END = {".", "?", "!", "।"}
PAUSE_SPLIT_SECONDS = 1.0
MAX_SEGMENT_SECONDS = 15.0


def parse_transcribe_json(data: dict) -> Transcript:
    results = data.get("results", {})
    items = results.get("items", [])
    words: list[Word] = []
    boundaries: set[int] = set()  # indices of words that end a sentence

    for item in items:
        alt = (item.get("alternatives") or [{}])[0]
        content = alt.get("content", "")
        if item.get("type") == "punctuation":
            if content in SENTENCE_END and words:
                boundaries.add(len(words) - 1)
            continue
        words.append(Word(
            text=content,
            start=float(item["start_time"]),
            end=float(item["end_time"]),
            confidence=float(alt.get("confidence", 1.0) or 1.0),
            language=item.get("language_code"),
        ))

    segments = build_segments(words, boundaries)
    full = " ".join(t["transcript"] for t in results.get("transcripts", [])) or " ".join(s.text for s in segments)
    language = data.get("results", {}).get("language_code") or _dominant_language(words)
    return Transcript(language=language, full_text=full, words=words, segments=segments)


def build_segments(words: list[Word], boundaries: set[int]) -> list[Segment]:
    segments: list[Segment] = []
    current: list[Word] = []

    def flush():
        if current:
            segments.append(Segment(
                index=len(segments),
                text=" ".join(w.text for w in current),
                start=current[0].start,
                end=current[-1].end,
                words=list(current),
            ))
            current.clear()

    for i, w in enumerate(words):
        if current and (w.start - current[-1].end > PAUSE_SPLIT_SECONDS
                        or w.end - current[0].start > MAX_SEGMENT_SECONDS):
            flush()
        current.append(w)
        if i in boundaries:
            flush()
    flush()
    return segments


def _dominant_language(words: list[Word]) -> str | None:
    counts: dict[str, int] = {}
    for w in words:
        if w.language:
            counts[w.language] = counts.get(w.language, 0) + 1
    return max(counts, key=counts.get) if counts else None
