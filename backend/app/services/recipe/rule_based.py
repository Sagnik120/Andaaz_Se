"""Deterministic, free, offline recipe builder. Baseline + fallback for the Strands agent."""
import re

from app.core.timefmt import mmss
from app.models import Cue, CueKind, FrameRef, Ingredient, Recipe, RecipeStep, Segment, Transcript
from app.services.cues import lexicon
from app.services.cues.detector import detect_dish, normalize

from .base import RecipeEngine, attach_frames

_MINUTE_WORDS = {"paanch": 5, "das": 10, "pandrah": 15, "bees": 20, "pachchis": 25, "tees": 30,
                 "five": 5, "ten": 10, "fifteen": 15, "twenty": 20, "thirty": 30}
_MINUTE_RE = re.compile(r"^(minute|minutes|min|mins|minat|मिनट)$")


def _explicit_quantity(tokens: list[str], idx: int) -> str | None:
    """Look for '<number> <unit>' within 4 tokens before an ingredient mention."""
    window = range(max(0, idx - 4), idx)
    for i in window:
        num = lexicon.NUMBER_WORDS.get(tokens[i]) or (tokens[i] if re.fullmatch(r"\d+(\.\d+)?|\d/\d", tokens[i]) else None)
        if num and i + 1 < len(tokens) and tokens[i + 1] in lexicon.UNITS:
            return f"{num} {lexicon.UNITS[tokens[i + 1]]}"
    return None


def _duration_hint(segment: Segment) -> str | None:
    toks = [normalize(w.text) for w in segment.words]
    for i in range(len(toks) - 1):
        if _MINUTE_RE.match(toks[i + 1]):
            n = _MINUTE_WORDS.get(toks[i]) or (int(toks[i]) if toks[i].isdigit() else None)
            if n:
                return f"~{n} min"
    return None


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def compose_instruction(templates: list[str], ingredients: list[str]) -> str:
    """['Wash {obj}', 'Grate {obj}'], ['carrots'] -> 'Wash and grate the carrots.'
    ['bring {obj} to a boil', 'let it cook'], ['milk'] -> 'Bring the milk to a boil, then let it cook.'"""
    templates = list(dict.fromkeys(templates))
    obj = f"the {_join(ingredients)}" if ingredients else "it"
    simple = [t.split()[0] for t in templates if re.fullmatch(r"[A-Z]\w* \{obj\}", t)]
    others = [t for t in templates if not re.fullmatch(r"[A-Z]\w* \{obj\}", t)]
    parts: list[str] = []
    if simple:
        parts.append(f"{_join([simple[0]] + [v.lower() for v in simple[1:]])} {obj}")
    for t in others:
        parts.append(t.replace("{obj}", obj if not parts else "it").replace("with the", "with"))
    text = ", then ".join(parts)
    return text[0].upper() + text[1:] + "."


class RuleBasedRecipeEngine(RecipeEngine):
    name = "rules"

    def build(self, transcript: Transcript, cues: list[Cue], frames: list[FrameRef]) -> Recipe:
        ingredients = self._ingredients(transcript, cues)
        steps = self._steps(transcript, cues)
        recipe = Recipe(
            title=detect_dish(transcript) or "Family Recipe",
            description="Recipe reconstructed from the cook's own words, with visual cues from the video.",
            ingredients=ingredients,
            steps=steps,
            cook_time_minutes=self._total_minutes(steps),
            tips=["Quantities marked ~ are estimates from vague cues like 'thoda sa' — adjust to taste."],
            engine=self.name,
        )
        return attach_frames(recipe, frames)

    # ---------------- ingredients ----------------
    def _ingredients(self, transcript: Transcript, cues: list[Cue]) -> list[Ingredient]:
        by_seg = {s.index: s for s in transcript.segments}
        found: dict[str, Ingredient] = {}
        rank = {"high": 2, "medium": 1, "low": 0}
        for cue in (c for c in cues if c.kind == CueKind.INGREDIENT):
            seg = by_seg[cue.segment_index]
            tokens = [normalize(w.text) for w in seg.words]
            idx = next(i for i, w in enumerate(seg.words) if w.start == cue.start)
            meta = lexicon.INGREDIENTS[cue.canonical]
            explicit = _explicit_quantity(tokens, idx)
            vague = next((c for c in cues if c.kind == CueKind.QUANTITY and c.segment_index == seg.index
                          and abs(c.start - cue.start) < 4.0), None)
            if explicit:
                ing = Ingredient(name=meta["name"], local_name=cue.phrase, quantity=explicit,
                                 original_phrase=explicit, confidence="high", source_timestamp=cue.start)
            elif vague:
                ing = Ingredient(name=meta["name"], local_name=cue.phrase, quantity=meta["vague"],
                                 original_phrase=vague.phrase, confidence="low", source_timestamp=vague.start,
                                 note=f"Estimated from '{vague.phrase}' (visual cue at {mmss(vague.start)})")
            else:
                ing = Ingredient(name=meta["name"], local_name=cue.phrase, quantity=meta["vague"],
                                 confidence="low", source_timestamp=cue.start,
                                 note="Quantity not mentioned — typical amount suggested")
            prev = found.get(cue.canonical)
            if prev is None or rank[ing.confidence] > rank[prev.confidence] or (
                    rank[ing.confidence] == rank[prev.confidence] and ing.original_phrase and not prev.original_phrase):
                found[cue.canonical] = ing
        return sorted(found.values(), key=lambda i: i.source_timestamp or 0)

    # ---------------- steps ----------------
    def _steps(self, transcript: Transcript, cues: list[Cue]) -> list[RecipeStep]:
        steps: list[RecipeStep] = []
        for seg in transcript.segments:
            seg_cues = [c for c in cues if c.segment_index == seg.index]
            actions = [c for c in seg_cues if c.kind == CueKind.ACTION]
            visuals = [c for c in seg_cues if c.kind == CueKind.VISUAL]
            ings = list(dict.fromkeys(lexicon.INGREDIENTS[c.canonical]["name"].split(" (")[0].lower()
                                      for c in seg_cues if c.kind == CueKind.INGREDIENT))
            if actions:
                instruction = compose_instruction([a.canonical for a in actions], ings)
                steps.append(RecipeStep(
                    number=len(steps) + 1, instruction=instruction, original_quote=seg.text,
                    visual_cue=f"Look for: \"{seg.text}\"" if visuals else None,
                    start=seg.start, end=seg.end, duration_hint=_duration_hint(seg),
                ))
            elif steps and (visuals or len(seg.words) >= 3):
                # Commentary without an action -> enrich the previous step (often the key visual cue!)
                prev = steps[-1]
                prev.original_quote = f"{prev.original_quote} {seg.text}".strip()
                prev.end = seg.end
                if visuals:
                    prev.visual_cue = f"Look for: \"{seg.text}\""
                prev.duration_hint = prev.duration_hint or _duration_hint(seg)
        return steps

    @staticmethod
    def _total_minutes(steps: list[RecipeStep]) -> int | None:
        mins = [int(re.sub(r"\D", "", s.duration_hint)) for s in steps if s.duration_hint]
        return sum(mins) or None
