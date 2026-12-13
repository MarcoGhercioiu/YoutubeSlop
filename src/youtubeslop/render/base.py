from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class RenderRequest:
    background: Path
    background_start: float
    voice_audio: Path
    duration: float
    captions_file: Path
    resolution: tuple[int, int]
    out_path: Path
    loop_background: bool = False


class Renderer(Protocol):
    def render(self, request: RenderRequest) -> Path: ...
