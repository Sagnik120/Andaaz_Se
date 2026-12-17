"""Find quantity / visual / ingredient / action cues in a timestamped transcript."""
import re

from app.models import Cue, CueKind, Segment, Transcript

from . import lexicon

_PUNCT = re.compile(r"[^\w\s/.\u0900-\u097F]", re.UNICODE)


def normalize(token: str) -> str:
    return _PUNCT.sub("", token.lower()).strip(".\u0964\u0965")


def _phrase_table() -> list[tuple[list[str], CueKind, str]]:
    table: list[tuple[list[str], CueKind, str]] = []
    for canon, meta in lexicon.INGREDIENTS.items():
        for alias in meta["aliases"]:
            table.append((alias.split(), CueKind.INGREDIENT, canon))
    for p in lexicon.VAGUE_QUANTITY:
        table.append((p.split(), CueKind.QUANTITY, "vague"))
    for p in lexicon.VISUAL:
        table.append((p.split(), CueKind.VISUAL, p))
    for p, verb in lexicon.ACTIONS.items():
        table.append((p.split(), CueKind.ACTION, verb))
    # longest phrases first so "thoda sa" wins over "thoda"
    table.sort(key=lambda t: -len(t[0]))
    return table


_TABLE = _phrase_table()


def detect_in_segment(segment: Segment) -> list[Cue]:
    tokens = [normalize(w.text) for w in segment.words]
    cues: list[Cue] = []
    taken: set[tuple[int, CueKind]] = set()
    for phrase, kind, canon in _TABLE:
        n = len(phrase)
        for i in range(len(tokens) - n + 1):
            if tokens[i:i + n] != phrase:
                continue
            span = range(i, i + n)
            if any((j, kind) in taken for j in span):
                continue
            taken.update((j, kind) for j in span)
            cues.append(Cue(
                kind=kind,
                phrase=" ".join(w.text for w in segment.words[i:i + n]),
                canonical=canon,
                start=segment.words[i].start,
                end=segment.words[i + n - 1].end,
                segment_index=segment.index,
            ))
    cues.sort(key=lambda c: c.start)
    return cues


def detect_cues(transcript: Transcript) -> list[Cue]:
    out: list[Cue] = []
    for seg in transcript.segments:
        out.extend(detect_in_segment(seg))
    return out


def detect_dish(transcript: Transcript) -> str | None:
    text = " " + " ".join(normalize(w.text) for w in transcript.words) + " "
    for dish, aliases in lexicon.DISHES.items():
        if any(f" {a} " in text for a in aliases):
            return dish
    return None
