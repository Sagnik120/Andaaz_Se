from app.services.cues.detector import detect_cues
from app.services.frames.planner import MIN_GAP_SECONDS, plan_frame_times


def test_cue_frames_and_segment_midpoints(transcript_factory):
    t = transcript_factory([(0, "gajar daalo ."), (5, "aisa rang chahiye .")])
    plan = plan_frame_times(t, detect_cues(t))
    reasons = [r for _, r in plan]
    assert any("segment 0" in r for r in reasons)          # no cue -> midpoint
    assert any("visual cue" in r for r in reasons)
    assert plan == sorted(plan)


def test_respects_gap_and_cap(sample_transcript):
    cues = detect_cues(sample_transcript)
    plan = plan_frame_times(sample_transcript, cues, max_frames=5)
    assert len(plan) == 5
    times = [t for t, _ in plan]
    assert all(b - a >= MIN_GAP_SECONDS for a, b in zip(times, times[1:]))


def test_clamps_to_duration(transcript_factory):
    t = transcript_factory([(9.5, "aisa .")])
    plan = plan_frame_times(t, detect_cues(t), duration=10.0)
    assert all(ts <= 9.9 for ts, _ in plan)
