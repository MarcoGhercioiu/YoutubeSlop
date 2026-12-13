"""Runs one template end to end: choose, write, speak, render, upload."""

from __future__ import annotations

import json
import random
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .agents import get_agent
from .captions import build_ass
from .footage import pick_clip, pick_start, probe_duration
from .models import RunResult
from .render.base import Renderer, RenderRequest
from .script.base import ScriptRequest, ScriptWriter
from .templates import Template
from .tts.base import TextToSpeech, TTSRequest
from .upload.base import Uploader, UploadRequest


def _slug(text: str, limit: int = 40) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:limit] or "video"


@dataclass
class Pipeline:
    writer: ScriptWriter
    tts: TextToSpeech
    renderer: Renderer
    uploader: Uploader
    output_dir: Path
    log: Callable[[str], None] = print

    def run(self, template: Template, seed: int | None = None, upload: bool = True) -> RunResult:
        rng = random.Random(seed)
        variation = template.choose(rng)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        run_dir = self.output_dir / template.id / f"{stamp}-{_slug(variation.topic)}"
        run_dir.mkdir(parents=True, exist_ok=True)
        self.log(f"Run folder: {run_dir}")
        self.log(f"Picked: {variation.as_dict()}")

        # Puzzle templates record the agent first, so the script can describe its moves.
        session = None
        if template.background.kind == "puzzle_agent":
            agent = get_agent(template.background.agent)
            session = agent.play(template.background.url, run_dir)

        self.log("Writing script...")
        script = self.writer.write(
            ScriptRequest(template, variation, context=session.as_context() if session else None)
        )
        (run_dir / "script.json").write_text(
            json.dumps(script.__dict__, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        self.log("Generating voice...")
        voice = self.tts.synthesize(
            TTSRequest(script.narration, variation.voice, variation.mood, run_dir / "voice.mp3")
        )

        captions_file = run_dir / "captions.ass"
        captions_file.write_text(
            build_ass(voice.words, template.captions, template.resolution), encoding="utf-8"
        )

        if session:
            background, start = session.recording, 0.0
            loop = session.duration < voice.duration
        else:
            background = pick_clip(template.background.directory, rng)
            clip_duration = probe_duration(background)
            start = pick_start(clip_duration, voice.duration, rng)
            loop = clip_duration < voice.duration

        self.log(f"Rendering over {background.name} from {start:.1f}s...")
        video = self.renderer.render(
            RenderRequest(
                background=background,
                background_start=start,
                voice_audio=voice.audio_path,
                duration=voice.duration,
                captions_file=captions_file,
                resolution=template.resolution,
                out_path=run_dir / "video.mp4",
                loop_background=loop,
            )
        )

        result = RunResult(
            run_dir=run_dir,
            template_id=template.id,
            choices={**variation.as_dict(), "background": background.name, "start": start},
            script=script,
            video_path=video,
        )
        if upload:
            self.log(f"Uploading as {template.upload.privacy}...")
            result.upload = self.uploader.upload(UploadRequest(video, script, template.upload))
            if result.upload.url:
                self.log(f"Uploaded: {result.upload.url}")

        (run_dir / "manifest.json").write_text(
            json.dumps(result.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return result
