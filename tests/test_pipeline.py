import json
from dataclasses import replace

import pytest

from youtubeslop.footage import probe_duration
from youtubeslop.pipeline import Pipeline
from youtubeslop.render.ffmpeg_renderer import FFmpegRenderer
from youtubeslop.script.fake_writer import FakeScriptWriter
from youtubeslop.templates import Background, find_template, load_template
from youtubeslop.tts.fake_tts import FakeTTS
from youtubeslop.upload.base import NoUpload

from .conftest import needs_ffmpeg


def _pipeline(tmp_path):
    return Pipeline(
        writer=FakeScriptWriter(),
        tts=FakeTTS(),
        renderer=FFmpegRenderer(preset="ultrafast"),
        uploader=NoUpload(),
        output_dir=tmp_path / "output",
        log=lambda *_: None,
    )


@needs_ffmpeg
def test_dry_run_end_to_end(tmp_path, example_template_path, background_dir, voice_env):
    template = load_template(example_template_path)
    template = replace(template, background=Background(kind="footage", directory=background_dir))

    result = _pipeline(tmp_path).run(template, seed=3, upload=True)

    assert result.video_path.exists()
    # The clip is 8s and the voice is longer, so this also covers looping footage.
    voice = probe_duration(result.run_dir / "voice.mp3")
    assert abs(probe_duration(result.video_path) - voice) < 0.5
    manifest = json.loads((result.run_dir / "manifest.json").read_text())
    assert manifest["template_id"] == "gameplay_story"
    assert manifest["upload"]["privacy"] == "not uploaded"


def test_wordle_template_stops_with_placeholder_message(tmp_path, voice_env):
    template = load_template(find_template("wordle_daily"))
    with pytest.raises(NotImplementedError, match="placeholder"):
        _pipeline(tmp_path).run(template, seed=1)
