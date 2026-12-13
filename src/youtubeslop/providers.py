"""Build each pipeline step from settings. Add a new provider by adding a branch here."""

from __future__ import annotations

from .config import Settings
from .render.base import Renderer
from .render.ffmpeg_renderer import FFmpegRenderer
from .script.base import ScriptWriter
from .tts.base import TextToSpeech
from .upload.base import NoUpload, Uploader


def make_script_writer(name: str, settings: Settings) -> ScriptWriter:
    if name == "anthropic":
        from .script.anthropic_writer import AnthropicScriptWriter

        return AnthropicScriptWriter(model=settings.anthropic_model)
    if name == "fake":
        from .script.fake_writer import FakeScriptWriter

        return FakeScriptWriter()
    raise ValueError(f"Unknown SCRIPT_PROVIDER {name!r} (expected anthropic or fake)")


def make_tts(name: str, settings: Settings) -> TextToSpeech:
    if name == "elevenlabs":
        from .tts.elevenlabs import ElevenLabsTTS

        return ElevenLabsTTS(settings.elevenlabs_api_key, settings.elevenlabs_model_id)
    if name == "fake":
        from .tts.fake_tts import FakeTTS

        return FakeTTS()
    raise ValueError(f"Unknown TTS_PROVIDER {name!r} (expected elevenlabs or fake)")


def make_renderer() -> Renderer:
    return FFmpegRenderer()


def make_uploader(name: str, settings: Settings) -> Uploader:
    if name == "youtube":
        from .upload.youtube import YouTubeUploader

        return YouTubeUploader(settings.youtube_client_secrets_file, settings.youtube_token_file)
    if name == "none":
        return NoUpload()
    raise ValueError(f"Unknown UPLOADER {name!r} (expected youtube or none)")
