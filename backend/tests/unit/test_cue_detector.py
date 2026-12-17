from app.models import CueKind
from app.services.cues.detector import detect_cues, detect_dish, normalize


def kinds(cues):
    return {(c.kind, c.canonical) for c in cues}


def test_detects_vague_quantity_prefers_longest_phrase(transcript_factory):
    cues = detect_cues(transcript_factory([(0, "thoda sa ghee daalo .")]))
    q = [c for c in cues if c.kind == CueKind.QUANTITY]
    assert len(q) == 1 and q[0].phrase == "thoda sa"
    assert (CueKind.INGREDIENT, "ghee") in kinds(cues)
    assert (CueKind.ACTION, "Add {obj}") in kinds(cues)


def test_detects_visual_cues_with_timestamps(transcript_factory):
    cues = detect_cues(transcript_factory([(5.0, "bhuno jab tak rang badle , aisa .")]))
    vis = [c for c in cues if c.kind == CueKind.VISUAL]
    assert {c.canonical for c in vis} >= {"jab tak", "rang", "aisa"}
    assert all(c.start >= 5.0 for c in vis)


def test_devanagari_and_english(transcript_factory):
    cues = detect_cues(transcript_factory([(0, "थोड़ा घी डालो ."), (3, "add some milk .")]))
    k = kinds(cues)
    assert (CueKind.INGREDIENT, "ghee") in k and (CueKind.INGREDIENT, "milk") in k
    assert sum(1 for c in cues if c.kind == CueKind.QUANTITY) == 2


def test_punctuation_is_normalised():
    assert normalize("Ghee,") == "ghee"
    assert normalize("घी।") == "घी"


def test_detect_dish(sample_transcript, transcript_factory):
    assert detect_dish(sample_transcript) == "Gajar ka Halwa"
    assert detect_dish(transcript_factory([(0, "kuch bhi .")])) is None
