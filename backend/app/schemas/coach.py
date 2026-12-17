from datetime import date as Date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

from backend.app.coach.settings import RULES

Label = Annotated[str, Field(min_length=1, max_length=100)]
Labels = Annotated[list[Label], Field(min_length=1, max_length=10)]
Length = Literal["short", "standard", "long"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Onboarding(Input):
    role: Label
    goal: Label
    languages: Labels
    recipients: Labels
    recipient_culture: Label | None = None
    preferred_lesson_length: Length = "standard"
    retention_days: int = Field(default=RULES["retention_days"], ge=0, le=30)


class ProfilePatch(Input):
    role: Label | None = None
    goal: Label | None = None
    languages: Labels | None = None
    recipients: Labels | None = None
    recipient_culture: Label | None = None
    preferred_lesson_length: Length | None = None
    retention_days: int | None = Field(default=None, ge=0, le=30)

    @model_validator(mode="after")
    def required_fields(self):
        if any(
            getattr(self, k) is None
            for k in self.model_fields_set - {"recipient_culture"}
        ):
            raise ValueError("Only recipient_culture can be cleared.")
        return self


class SituationInput(Input):
    type: Label
    date: Date
    recipient: Label
    recipient_culture: Label | None = None
    notes: str | None = Field(default=None, max_length=400)
    pattern: Label | None = None


class Decision(Input):
    receipt: str = Field(min_length=1, max_length=3000)
    text: str = Field(min_length=1, max_length=2000)
    action: Literal["accept", "edit", "override"]
    confirmed: Literal[True]


class ExamplePatch(Input):
    text: str | None = Field(min_length=1, max_length=2000)


class Completion(Input):
    answers: list[Annotated[StrictInt, Field(ge=0, le=1)]] = Field(
        default_factory=list, max_length=2
    )
    skip: bool = False

    @model_validator(mode="after")
    def validate_action(self):
        if self.skip == bool(self.answers):
            raise ValueError("Either skip or submit answers.")
        return self
