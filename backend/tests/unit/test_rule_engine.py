from app.models import FrameRef
from app.services.cues.detector import detect_cues
from app.services.recipe.rule_based import RuleBasedRecipeEngine, compose_instruction


def build(t, frames=()):
    return RuleBasedRecipeEngine().build(t, detect_cues(t), list(frames))


def test_compose_instruction():
    assert compose_instruction(["Wash {obj}", "Peel {obj}", "Grate {obj}"], ["carrots"]) == "Wash, peel and grate the carrots."
    assert compose_instruction(["bring {obj} to a boil", "let it cook"], ["milk"]) == "Bring the milk to a boil, then let it cook."
    assert compose_instruction(["Garnish with {obj}"], ["cashews", "almonds"]) == "Garnish with cashews and almonds."
    assert compose_instruction(["keep stirring"], []) == "Keep stirring."


def test_explicit_quantity_is_high_confidence(transcript_factory):
    r = build(transcript_factory([(0, "ek kilo gajar daalo .")]))
    ing = r.ingredients[0]
    assert ing.quantity == "1 kg" and ing.confidence == "high"


def test_vague_quantity_becomes_practical_range(transcript_factory):
    r = build(transcript_factory([(18, "thoda sa ghee daalo .")]))
    ghee = r.ingredients[0]
    assert ghee.name == "Ghee" and ghee.quantity == "~2 tbsp"
    assert ghee.confidence == "low" and ghee.original_phrase == "thoda sa"
    assert "0:18" in ghee.note


def test_visual_commentary_attaches_to_previous_step(transcript_factory):
    r = build(transcript_factory([(0, "gajar bhuno ."), (3, "jab tak rang gehra na ho , aisa .")]))
    assert len(r.steps) == 1
    assert r.steps[0].visual_cue and "rang" in r.steps[0].visual_cue
    assert r.steps[0].end > 3


def test_frames_attached_to_steps(transcript_factory):
    t = transcript_factory([(0, "gajar bhuno ."), (10, "doodh daalo .")])
    frames = [FrameRef(timestamp=0.5, key="a", url="u0", reason="segment 0 midpoint"),
              FrameRef(timestamp=10.4, key="b", url="u1", reason="segment 1 midpoint")]
    r = build(t, frames)
    assert [s.frame_url for s in r.steps] == ["u0", "u1"]


def test_full_sample(sample_transcript):
    r = build(sample_transcript)
    assert r.title == "Gajar ka Halwa"
    names = {i.name for i in r.ingredients}
    assert {"Carrots (grated)", "Ghee", "Full-cream milk", "Sugar", "Cardamom powder"} <= names
    assert len(r.steps) >= 8
    assert r.cook_time_minutes == 30
    assert [s.number for s in r.steps] == list(range(1, len(r.steps) + 1))
