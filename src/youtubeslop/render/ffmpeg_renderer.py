"""Render with FFmpeg: crop the background to size, add the voice, burn in captions."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .base import RenderRequest


class FFmpegRenderer:
    def __init__(self, preset: str = "veryfast", crf: int = 20):
        self.preset = preset
        self.crf = crf

    def build_command(self, request: RenderRequest) -> list[str]:
        width, height = request.resolution
        # Fill the frame, then centre-crop, so any source aspect ratio works.
        video_filter = (
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps=30,"
            f"ass={request.captions_file.name}[v]"
        )
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        if request.loop_background:
            cmd += ["-stream_loop", "-1"]
        cmd += [
            "-ss",
            f"{request.background_start:.3f}",
            "-i",
            str(request.background.resolve()),
            "-i",
            str(request.voice_audio.resolve()),
            "-filter_complex",
            video_filter,
            "-map",
            "[v]",
            "-map",
            "1:a",
            "-t",
            f"{request.duration:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            self.preset,
            "-crf",
            str(self.crf),
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(request.out_path.resolve()),
        ]
        return cmd

    def render(self, request: RenderRequest) -> Path:
        request.out_path.parent.mkdir(parents=True, exist_ok=True)
        # Run inside the captions folder so the ass filter gets a plain file name
        # (FFmpeg filter paths need awkward escaping otherwise).
        subprocess.run(self.build_command(request), check=True, cwd=request.captions_file.parent)
        return request.out_path
