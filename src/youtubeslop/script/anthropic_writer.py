"""Script writer backed by the Claude API."""

from __future__ import annotations

import json

import anthropic

from ..models import Script
from .base import ScriptRequest

SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {
        "narration": {"type": "string"},
        "title": {"type": "string"},
        "description": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["narration", "title", "description", "tags"],
    "additionalProperties": False,
}


class ScriptRefused(RuntimeError):
    pass


class AnthropicScriptWriter:
    def __init__(self, model: str = "claude-opus-5-5", client: anthropic.Anthropic | None = None):
        self.model = model
        # The zero-argument client reads ANTHROPIC_API_KEY or an `ant auth login` profile.
        self.client = client or anthropic.Anthropic()

    def write(self, request: ScriptRequest) -> Script:
        response = self.client.beta.messages.create(
            model=self.model,
            max_tokens=16000,
            system=request.template.system_prompt,
            messages=[{"role": "user", "content": request.user_prompt()}],
            output_config={
                "effort": "medium",
                "format": {"type": "json_schema", "schema": SCRIPT_SCHEMA},
            },
            # If a safety classifier declines, retry on a fallback model in the same call.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        if response.stop_reason == "refusal":
            raise ScriptRefused(f"The model declined to write this script: {response.stop_details}")
        if response.stop_reason == "max_tokens":
            raise RuntimeError("Script was cut off at max_tokens; shorten the target length.")
        text = next(block.text for block in response.content if block.type == "text")
        return parse_script(text)


def parse_script(text: str) -> Script:
    data = json.loads(text)
    return Script(
        narration=data["narration"].strip(),
        title=data["title"].strip()[:100],  # YouTube's title limit
        description=data["description"].strip(),
        tags=[t.strip() for t in data.get("tags", []) if t.strip()],
    )
