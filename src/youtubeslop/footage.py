"""Pick background clips and read media durations."""

from __future__ import annotations

import json
import random
import subprocess
from pathlib import Path

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(json.loads(result.stdout)["format"]["duration"])


def pick_clip(directory: Path, rng: random.Random) -> Path:
    if not directory.is_dir():
        raise FileNotFoundError(
            f"Background folder {directory} does not exist. Add footage there first."
        )
    clips = sorted(p for p in directory.iterdir() if p.suffix.lower() in VIDEO_EXTENSIONS)
    if not clips:
        raise FileNotFoundError(f"No video files in {directory}.")
    return rng.choice(clips)


def pick_start(clip_duration: float, needed: float, rng: random.Random) -> float:
    """A random start point that leaves enough footage; 0 if the clip is too short (it loops)."""
    slack = clip_duration - needed
    return rng.uniform(0, slack) if slack > 0 else 0.0
