"""Strands engine tested with a fake agent: no Bedrock call, no cost, no strands install needed."""
from types import SimpleNamespace

from app.models import FrameRef, Recipe, RecipeStep
from app.services.cues.detector import detect_cues
from app.services.recipe.strands_agent import StrandsRecipeEngine, build_prompt


def frames():
    return [FrameRef(timestamp=1.0, key="k1", url="u1", reason="visual cue: 'aisa'")]


def test_uses_agent_structured_output(transcript_factory):
    t = transcript_factory([(0, "thoda sa ghee daalo , aisa .")])
    captured = {}

    def factory(fr):
        def agent(prompt, structured_output_model):
            captured["prompt"] = prompt
            assert structured_output_model is Recipe
            return SimpleNamespace(structured_output=Recipe(title="Halwa", steps=[
                RecipeStep(number=1, instruction="Add ghee", start=0, end=2, frame_timestamp=1.0)]))
        return agent

    r = StrandsRecipeEngine(storage=None, model_id="m", region="r", agent_factory=factory).build(t, detect_cues(t), frames())
    assert r.engine == "strands" and r.steps[0].frame_url == "u1"
    assert "thoda sa" in captured["prompt"] and "1.00s" in captured["prompt"]


def test_falls_back_to_rules_on_error(transcript_factory):
    t = transcript_factory([(0, "ghee daalo .")])

    def broken(_):
        raise RuntimeError("no bedrock access")

    r = StrandsRecipeEngine(None, "m", "r", agent_factory=broken).build(t, detect_cues(t), frames())
    assert r.engine == "rules" and any("offline rule engine" in tip for tip in r.tips)


def test_prompt_contains_transcript(sample_transcript):
    p = build_prompt(sample_transcript, detect_cues(sample_transcript), frames(), Recipe(title="x"))
    assert "gajar ka halwa" in p.lower() and "DETECTED CUES" in p
