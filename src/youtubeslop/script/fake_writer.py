"""Offline stand-in that returns a canned script. Used for dry runs and tests."""

from __future__ import annotations

from ..models import Script
from .base import ScriptRequest


class FakeScriptWriter:
    def write(self, request: ScriptRequest) -> Script:
        v = request.variation
        sentence = (
            f"This is a placeholder story about {v.topic}, told in a {v.mood.name} voice. "
            "Swap in a real script provider to hear something worth watching. "
        )
        words = sentence.split()
        target = max(10, min(v.target_words, 60))
        narration = " ".join((words * (target // len(words) + 1))[:target])
        return Script(
            narration=narration,
            title=f"[dry run] {v.topic}"[:100],
            description=f"Dry run of the {request.template.id} template.",
            tags=["dry run"],
        )
