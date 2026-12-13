"""Video templates: one YAML file per video type.

A template fixes the shape of a video (background, length, caption style, upload
settings) and holds *pools* of topics, voices, moods and title styles. Each run picks
one item from each pool, so videos made from the same template still differ.
"""

from __future__ import annotations

import os
import random
from dataclasses import dataclass, field
from pathlib import Path

import yaml

FORMATS = {
    "vertical": (1080, 1920),  # YouTube Shorts
    "landscape": (1920, 1080),
}


class TemplateError(ValueError):
    pass


@dataclass(frozen=True)
class Voice:
    name: str
    voice_id: str  # may reference an env var, e.g. "${ELEVENLABS_VOICE_CALM}"

    def resolved_id(self) -> str:
        resolved = os.path.expandvars(self.voice_id)
        if not resolved or "$" in resolved:
            raise TemplateError(
                f"Voice '{self.name}' points at {self.voice_id!r}, which is not set. "
                "Add the voice ID to your .env file."
            )
        return resolved


@dataclass(frozen=True)
class Mood:
    name: str
    direction: str  # tone guidance given to the script writer
    stability: float = 0.5  # TTS settings: lower = more expressive
    style: float = 0.3


@dataclass(frozen=True)
class Background:
    kind: str  # "footage" or "puzzle_agent"
    directory: Path | None = None  # footage: folder of clips to cut from
    agent: str | None = None  # puzzle_agent: which agent plays (e.g. "wordle")
    url: str | None = None


@dataclass(frozen=True)
class Captions:
    words_per_chunk: int = 3
    font: str = "Arial Black"
    font_size: int = 88
    position: str = "middle"  # middle | bottom


@dataclass(frozen=True)
class UploadSettings:
    privacy: str = "private"  # private | unlisted | public
    category_id: str = "20"  # 20 = Gaming
    made_for_kids: bool = False
    contains_synthetic_media: bool = True
    default_tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Template:
    id: str
    name: str
    format: str
    min_seconds: int
    max_seconds: int
    background: Background
    system_prompt: str
    story_prompt: str
    topics: tuple[str, ...]
    title_styles: tuple[str, ...]
    voices: tuple[Voice, ...]
    moods: tuple[Mood, ...]
    captions: Captions = field(default_factory=Captions)
    upload: UploadSettings = field(default_factory=UploadSettings)
    source_path: Path | None = None

    @property
    def resolution(self) -> tuple[int, int]:
        return FORMATS[self.format]

    def choose(self, rng: random.Random) -> Variation:
        """Pick one topic, voice, mood, title style and target length for a run."""
        seconds = rng.randint(self.min_seconds, self.max_seconds)
        return Variation(
            topic=rng.choice(self.topics),
            voice=rng.choice(self.voices),
            mood=rng.choice(self.moods),
            title_style=rng.choice(self.title_styles),
            target_seconds=seconds,
            # About 2.6 spoken words per second for natural narration.
            target_words=round(seconds * 2.6),
        )


@dataclass(frozen=True)
class Variation:
    topic: str
    voice: Voice
    mood: Mood
    title_style: str
    target_seconds: int
    target_words: int

    def as_dict(self) -> dict:
        return {
            "topic": self.topic,
            "voice": self.voice.name,
            "mood": self.mood.name,
            "title_style": self.title_style,
            "target_seconds": self.target_seconds,
            "target_words": self.target_words,
        }


def _require(data: dict, key: str, where: str):
    if key not in data or data[key] in (None, "", []):
        raise TemplateError(f"{where}: missing '{key}'")
    return data[key]


def load_template(path: str | os.PathLike) -> Template:
    path = Path(path)
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    where = str(path)

    fmt = data.get("format", "vertical")
    if fmt not in FORMATS:
        raise TemplateError(f"{where}: format must be one of {sorted(FORMATS)}")

    duration = _require(data, "duration_seconds", where)
    min_s, max_s = int(duration["min"]), int(duration["max"])
    if not 0 < min_s <= max_s:
        raise TemplateError(f"{where}: duration_seconds needs 0 < min <= max")

    bg = _require(data, "background", where)
    kind = bg.get("kind")
    if kind == "footage":
        directory = Path(_require(bg, "directory", f"{where} background"))
        if not directory.is_absolute():
            # Relative to the repo root (the template folder's parent).
            directory = (path.parent.parent / directory).resolve()
        background = Background(kind=kind, directory=directory)
    elif kind == "puzzle_agent":
        background = Background(
            kind=kind, agent=_require(bg, "agent", f"{where} background"), url=bg.get("url")
        )
    else:
        raise TemplateError(f"{where}: background.kind must be 'footage' or 'puzzle_agent'")

    script = _require(data, "script", where)
    voices = tuple(Voice(**v) for v in _require(data, "voices", where))
    moods = tuple(Mood(**m) for m in _require(data, "moods", where))
    upload = data.get("upload", {}) or {}

    return Template(
        id=_require(data, "id", where),
        name=data.get("name", data["id"]),
        format=fmt,
        min_seconds=min_s,
        max_seconds=max_s,
        background=background,
        system_prompt=_require(script, "system_prompt", f"{where} script"),
        story_prompt=_require(script, "story_prompt", f"{where} script"),
        topics=tuple(_require(script, "topics", f"{where} script")),
        title_styles=tuple(_require(script, "title_styles", f"{where} script")),
        voices=voices,
        moods=moods,
        captions=Captions(**(data.get("captions") or {})),
        upload=UploadSettings(
            privacy=upload.get("privacy", "private"),
            category_id=str(upload.get("category_id", "20")),
            made_for_kids=bool(upload.get("made_for_kids", False)),
            contains_synthetic_media=bool(upload.get("contains_synthetic_media", True)),
            default_tags=tuple(upload.get("default_tags", ())),
        ),
        source_path=path,
    )


def find_template(name_or_path: str, templates_dir: Path = Path("templates")) -> Path:
    """Accept a template id ("gameplay_story") or a path to a YAML file."""
    candidate = Path(name_or_path)
    if candidate.suffix in (".yaml", ".yml") and candidate.exists():
        return candidate
    for suffix in (".yaml", ".yml"):
        candidate = templates_dir / f"{name_or_path}{suffix}"
        if candidate.exists():
            return candidate
    raise TemplateError(f"No template named {name_or_path!r} in {templates_dir}/")


def list_templates(templates_dir: Path = Path("templates")) -> list[Path]:
    return sorted(p for p in templates_dir.glob("*.y*ml"))
