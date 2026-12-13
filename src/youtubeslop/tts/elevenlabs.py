"""ElevenLabs text to speech, using the endpoint that also returns timings."""

from __future__ import annotations

import base64

import httpx

from ..models import Voiceover
from .base import TTSRequest, words_from_characters

API_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"


class ElevenLabsTTS:
    def __init__(
        self, api_key: str, model_id: str = "eleven_multilingual_v2", timeout: float = 120
    ):
        if not api_key:
            raise ValueError("ELEVENLABS_API_KEY is not set. Add it to your .env file.")
        self.api_key = api_key
        self.model_id = model_id
        self.timeout = timeout

    def synthesize(self, request: TTSRequest) -> Voiceover:
        response = httpx.post(
            API_URL.format(voice_id=request.voice.resolved_id()),
            params={"output_format": "mp3_44100_128"},
            headers={"xi-api-key": self.api_key},
            json={
                "text": request.text,
                "model_id": self.model_id,
                "voice_settings": {
                    "stability": request.mood.stability,
                    "similarity_boost": 0.75,
                    "style": request.mood.style,
                    "use_speaker_boost": True,
                },
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()

        request.out_path.parent.mkdir(parents=True, exist_ok=True)
        request.out_path.write_bytes(base64.b64decode(data["audio_base64"]))

        alignment = data.get("normalized_alignment") or data["alignment"]
        words = words_from_characters(
            alignment["characters"],
            alignment["character_start_times_seconds"],
            alignment["character_end_times_seconds"],
        )
        duration = words[-1].end if words else 0.0
        return Voiceover(audio_path=request.out_path, duration=duration, words=words)
