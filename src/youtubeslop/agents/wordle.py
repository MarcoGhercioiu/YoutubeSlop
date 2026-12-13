"""PLACEHOLDER: an agent that plays a Wordle-style puzzle while the screen is recorded.

Planned design (not built yet):
  1. Launch Chromium with Playwright and record video (`record_video_dir`).
  2. Read the board state from the page after each guess.
  3. Ask Claude for the next guess given the clues so far (a small tool-use loop).
  4. Log each guess and its colours as a move, so the script writer can narrate
     the reasoning ("two greens, so it has to end in -ATE...").
  5. Stop on a win or after six guesses, save the recording, return an AgentSession.

Check the puzzle site's terms before automating it; a self-hosted clone avoids the question.
"""

from __future__ import annotations

from pathlib import Path

from .base import AgentSession


class WordleAgent:
    def play(self, url: str | None, out_dir: Path) -> AgentSession:
        raise NotImplementedError(
            "The Wordle agent is a placeholder. See src/youtubeslop/agents/wordle.py "
            "for the planned design."
        )
