from enum import Enum

from pydantic import BaseModel


class CueKind(str, Enum):
    QUANTITY = "quantity"      # "thoda sa", "itna", "andaaz se"
    VISUAL = "visual"          # "rang", "aisa", "jab tak", "dekho"
    INGREDIENT = "ingredient"  # "ghee", "gajar"
    ACTION = "action"          # "daalo", "bhuno", "pakne do"


class Cue(BaseModel):
    kind: CueKind
    phrase: str           # the matched phrase as spoken
    canonical: str        # normalised key (e.g. "ghee", "vague_small")
    start: float
    end: float
    segment_index: int


class FrameRef(BaseModel):
    timestamp: float
    key: str              # storage key (S3 key or local path key)
    url: str              # browser-loadable URL
    reason: str = ""      # why this frame was chosen
