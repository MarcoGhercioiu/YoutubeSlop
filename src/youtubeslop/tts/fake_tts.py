"""Offline stand-in: writes a quiet tone and spaces the words evenly."""

from __future__ import annotations

import subprocess

from ..models import Voiceover, WordTiming
from .base import TTSRequest

SECONDS_PER_WORD = 0.38


class FakeTTS:
    def synthesize(self, request: TTSRequest) -> Voiceover:
        words = request.text.split()
        duration = max(1.0, len(words) * SECONDS_PER_WORD)
        request.out_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"sine=frequency=220:duration={duration:.2f}",
                "-filter:a",
                "volume=0.05",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "64k",
                str(request.out_path),
            ],
            check=True,
        )
        timings = [
            WordTiming(w, i * SECONDS_PER_WORD, (i + 0.9) * SECONDS_PER_WORD)
            for i, w in enumerate(words)
        ]
        return Voiceover(audio_path=request.out_path, duration=duration, words=timings)
