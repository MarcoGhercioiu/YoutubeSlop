import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HAS_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
needs_ffmpeg = pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg not installed")


@pytest.fixture
def example_template_path() -> Path:
    return ROOT / "templates" / "gameplay_story.yaml"


@pytest.fixture
def voice_env(monkeypatch):
    for name in ("STORYTELLER", "CALM", "HYPE"):
        monkeypatch.setenv(f"ELEVENLABS_VOICE_{name}", f"test-voice-{name.lower()}")


@pytest.fixture
def background_dir(tmp_path) -> Path:
    """A generated 8-second test-pattern clip, so no media lives in the repo."""
    folder = tmp_path / "backgrounds"
    folder.mkdir()
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc=size=640x360:rate=30:duration=8",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(folder / "clip.mp4"),
        ],
        check=True,
    )
    return folder
