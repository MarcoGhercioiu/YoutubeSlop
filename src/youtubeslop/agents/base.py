from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


@dataclass
class AgentSession:
    """A recorded play-through: the screen recording plus a log of moves for the script."""

    recording: Path
    duration: float
    moves: list[str] = field(default_factory=list)

    def as_context(self) -> str:
        return "\n".join(f"{i + 1}. {move}" for i, move in enumerate(self.moves))


class PuzzleAgent(Protocol):
    def play(self, url: str | None, out_dir: Path) -> AgentSession: ...


def get_agent(name: str) -> PuzzleAgent:
    if name == "wordle":
        from .wordle import WordleAgent

        return WordleAgent()
    raise ValueError(f"Unknown puzzle agent {name!r}")
