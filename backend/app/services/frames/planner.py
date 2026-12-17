"""Decide WHICH timestamps to grab frames at (pure logic, easily unit-tested)."""
from app.models import Cue, CueKind, Transcript

# A visual/quantity cue ("aisa", "thoda sa") usually refers to what's on screen
# right as / slightly after it's said -> sample a little after the phrase.
CUE_OFFSET_SECONDS = 0.5
MIN_GAP_SECONDS = 1.0


def plan_frame_times(transcript: Transcript, cues: list[Cue], max_frames: int = 16,
                     duration: float | None = None) -> list[tuple[float, str]]:
    candidates: list[tuple[float, str, int]] = []  # (time, reason, priority: lower = more important)
    cue_segments = set()
    for c in cues:
        if c.kind in (CueKind.VISUAL, CueKind.QUANTITY):
            candidates.append((c.end + CUE_OFFSET_SECONDS, f"{c.kind.value} cue: '{c.phrase}'", 0))
            cue_segments.add(c.segment_index)
    # Every segment gets a midpoint frame so each recipe step can have a picture.
    for seg in transcript.segments:
        if seg.index not in cue_segments:
            candidates.append(((seg.start + seg.end) / 2, f"segment {seg.index} midpoint", 1))

    if duration is not None:
        candidates = [(min(t, max(0.0, duration - 0.1)), r, p) for t, r, p in candidates]

    # keep high-priority first, drop near-duplicates, cap count
    chosen: list[tuple[float, str]] = []
    for t, reason, _ in sorted(candidates, key=lambda c: (c[2], c[0])):
        if all(abs(t - ct) >= MIN_GAP_SECONDS for ct, _ in chosen):
            chosen.append((round(t, 2), reason))
        if len(chosen) >= max_frames:
            break
    return sorted(chosen)
