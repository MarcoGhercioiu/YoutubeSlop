from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from ..models import Voiceover, WordTiming
from ..templates import Mood, Voice


@dataclass(frozen=True)
class TTSRequest:
    text: str
    voice: Voice
    mood: Mood
    out_path: Path


class TextToSpeech(Protocol):
    def synthesize(self, request: TTSRequest) -> Voiceover: ...


def words_from_characters(
    characters: list[str], starts: list[float], ends: list[float]
) -> list[WordTiming]:
    """Group character-level timings (as ElevenLabs returns them) into words."""
    words: list[WordTiming] = []
    current, w_start, w_end = "", None, None
    for ch, start, end in zip(characters, starts, ends, strict=True):
        if ch.isspace():
            if current:
                words.append(WordTiming(current, w_start, w_end))
            current, w_start, w_end = "", None, None
            continue
        if not current:
            w_start = start
        current += ch
        w_end = end
    if current:
        words.append(WordTiming(current, w_start, w_end))
    return words
