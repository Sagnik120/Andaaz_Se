from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low"]


class Ingredient(BaseModel):
    name: str = Field(description="English name, e.g. 'Ghee'")
    local_name: str | None = Field(default=None, description="Name as spoken, e.g. 'ghee', 'gajar'")
    quantity: str = Field(description="Practical quantity, e.g. '~2 tbsp' or '1 kg'")
    original_phrase: str | None = Field(default=None, description="What the cook said, e.g. 'thoda sa'")
    confidence: Confidence = "medium"
    source_timestamp: float | None = Field(default=None, description="Seconds into the video")
    note: str | None = None


class RecipeStep(BaseModel):
    number: int
    instruction: str = Field(description="Beginner-friendly instruction in English")
    original_quote: str | None = Field(default=None, description="What the cook actually said")
    visual_cue: str | None = Field(default=None, description="What it should look/smell/feel like")
    start: float = 0.0
    end: float = 0.0
    frame_url: str | None = None
    frame_timestamp: float | None = None
    duration_hint: str | None = None


class Recipe(BaseModel):
    title: str
    description: str | None = None
    servings: str | None = None
    prep_time_minutes: int | None = None
    cook_time_minutes: int | None = None
    ingredients: list[Ingredient] = Field(default_factory=list)
    steps: list[RecipeStep] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)
    engine: str = "rules"
