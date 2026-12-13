from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from ..models import Script, UploadResult
from ..templates import UploadSettings


@dataclass(frozen=True)
class UploadRequest:
    video_path: Path
    script: Script
    settings: UploadSettings


class Uploader(Protocol):
    def upload(self, request: UploadRequest) -> UploadResult: ...


class NoUpload:
    """Keeps the video on disk only."""

    def upload(self, request: UploadRequest) -> UploadResult:
        return UploadResult(video_id=None, url=None, privacy="not uploaded")
