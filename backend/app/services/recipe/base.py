from abc import ABC, abstractmethod

from app.models import Cue, FrameRef, Recipe, Transcript


class RecipeEngine(ABC):
    name: str = "base"

    @abstractmethod
    def build(self, transcript: Transcript, cues: list[Cue], frames: list[FrameRef]) -> Recipe: ...


def nearest_frame(frames: list[FrameRef], start: float, end: float) -> FrameRef | None:
    """Prefer a frame inside [start, end+1.5]; otherwise the closest one to the step."""
    if not frames:
        return None
    inside = [f for f in frames if start <= f.timestamp <= end + 1.5]
    if inside:
        cue_frames = [f for f in inside if "cue" in f.reason]
        return (cue_frames or inside)[-1]  # last cue frame = "it should look like THIS"
    mid = (start + end) / 2
    return min(frames, key=lambda f: abs(f.timestamp - mid))


def attach_frames(recipe: Recipe, frames: list[FrameRef]) -> Recipe:
    for step in recipe.steps:
        if step.frame_timestamp is not None:
            f = min(frames, key=lambda fr: abs(fr.timestamp - step.frame_timestamp), default=None)
        else:
            f = nearest_frame(frames, step.start, step.end)
        if f:
            step.frame_url, step.frame_timestamp = f.url, f.timestamp
    return recipe
