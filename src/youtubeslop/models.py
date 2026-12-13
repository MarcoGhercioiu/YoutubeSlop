"""Plain data passed between pipeline steps."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class WordTiming:
    """One spoken word and when it is heard, in seconds from the start of the audio."""

    word: str
    start: float
    end: float


@dataclass
class Script:
    """What the script writer returns: the narration plus upload metadata."""

    narration: str
    title: str
    description: str
    tags: list[str] = field(default_factory=list)


@dataclass
class Voiceover:
    audio_path: Path
    duration: float
    words: list[WordTiming]


@dataclass
class UploadResult:
    video_id: str | None
    url: str | None
    privacy: str


@dataclass
class RunResult:
    """Everything one run produced, written to manifest.json in the run folder."""

    run_dir: Path
    template_id: str
    choices: dict
    script: Script
    video_path: Path | None = None
    upload: UploadResult | None = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["run_dir"] = str(self.run_dir)
        data["video_path"] = str(self.video_path) if self.video_path else None
        return data
