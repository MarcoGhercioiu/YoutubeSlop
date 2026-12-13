from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..models import Script
from ..templates import Template, Variation


@dataclass(frozen=True)
class ScriptRequest:
    template: Template
    variation: Variation
    # Extra material for the writer, e.g. the moves a puzzle agent made.
    context: str | None = None

    def user_prompt(self) -> str:
        v = self.variation
        prompt = self.template.story_prompt.format(
            topic=v.topic,
            mood=v.mood.name,
            mood_direction=v.mood.direction,
            target_words=v.target_words,
            target_seconds=v.target_seconds,
        )
        prompt += (
            f"\n\nTitle style: {v.title_style}"
            "\nReturn the narration exactly as it should be spoken: no stage directions, "
            "no emoji, no hashtags, no speaker labels."
        )
        if self.context:
            prompt += f"\n\nWhat happened on screen, in order:\n{self.context}"
        return prompt


class ScriptWriter(Protocol):
    def write(self, request: ScriptRequest) -> Script: ...
