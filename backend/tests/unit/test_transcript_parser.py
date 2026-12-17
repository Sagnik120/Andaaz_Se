from app.services.transcription.parser import parse_transcribe_json
from tests.conftest import make_transcribe_json


def test_parses_words_with_timestamps():
    t = parse_transcribe_json(make_transcribe_json([(1.0, "ghee daalo .")]))
    assert [w.text for w in t.words] == ["ghee", "daalo"]
    assert t.words[0].start == 1.0 and t.words[0].language == "hi-IN"


def test_splits_segments_on_punctuation_and_pauses():
    t = parse_transcribe_json(make_transcribe_json([(0.0, "ab gajar daalo ."), (1.2, "bhuno"), (10.0, "doodh daalo")]))
    assert [s.text for s in t.segments] == ["ab gajar daalo", "bhuno", "doodh daalo"]
    assert t.segments[2].start == 10.0


def test_long_monologue_is_capped(transcript_factory):
    long = " ".join(["chalate"] * 60)  # ~21s with no punctuation
    t = transcript_factory([(0.0, long)])
    assert len(t.segments) >= 2
    assert all(s.end - s.start <= 15.5 for s in t.segments)


def test_empty_results():
    t = parse_transcribe_json({"results": {"items": [], "transcripts": []}})
    assert t.words == [] and t.segments == []


def test_sample_fixture_parses(sample_transcript):
    assert sample_transcript.language == "hi-IN"
    assert len(sample_transcript.segments) >= 10
