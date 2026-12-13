"""Settings read from the environment (and a local .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _env(name: str, default: str = "") -> str:
    value = os.environ.get(name, default)
    # Allow trailing comments in .env lines like `TTS_PROVIDER=fake  # note`.
    return value.split("#", 1)[0].strip() if value else default


@dataclass(frozen=True)
class Settings:
    script_provider: str
    tts_provider: str
    uploader: str
    anthropic_model: str
    elevenlabs_api_key: str
    elevenlabs_model_id: str
    youtube_client_secrets_file: Path
    youtube_token_file: Path
    output_dir: Path

    @classmethod
    def load(cls, env_file: str | os.PathLike | None = None) -> Settings:
        load_dotenv(env_file or ".env", override=False)
        return cls(
            script_provider=_env("SCRIPT_PROVIDER", "anthropic"),
            tts_provider=_env("TTS_PROVIDER", "elevenlabs"),
            uploader=_env("UPLOADER", "youtube"),
            anthropic_model=_env("ANTHROPIC_MODEL", "claude-opus-5-5"),
            elevenlabs_api_key=_env("ELEVENLABS_API_KEY"),
            elevenlabs_model_id=_env("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
            youtube_client_secrets_file=Path(
                _env("YOUTUBE_CLIENT_SECRETS_FILE", ".secrets/client_secret.json")
            ),
            youtube_token_file=Path(_env("YOUTUBE_TOKEN_FILE", ".secrets/youtube_token.json")),
            output_dir=Path(_env("OUTPUT_DIR", "output")),
        )
