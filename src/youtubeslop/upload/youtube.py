"""Upload to YouTube with the Data API v3, using a desktop OAuth client."""

from __future__ import annotations

from pathlib import Path

from ..models import UploadResult
from .base import UploadRequest

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def authorize(client_secrets_file: Path, token_file: Path):
    """Return valid credentials, opening a browser sign-in the first time.

    The refresh token is saved to `token_file` (gitignored) so later runs need no sign-in.
    """
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = None
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        if not client_secrets_file.exists():
            raise FileNotFoundError(
                f"OAuth client file not found at {client_secrets_file}. "
                "See the README section on YouTube setup."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(client_secrets_file), SCOPES)
        creds = flow.run_local_server(port=0)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(creds.to_json(), encoding="utf-8")
    return creds


class YouTubeUploader:
    def __init__(self, client_secrets_file: Path, token_file: Path):
        self.client_secrets_file = client_secrets_file
        self.token_file = token_file

    def upload(self, request: UploadRequest) -> UploadResult:
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload

        creds = authorize(self.client_secrets_file, self.token_file)
        youtube = build("youtube", "v3", credentials=creds)
        settings = request.settings
        tags = list(dict.fromkeys([*settings.default_tags, *request.script.tags]))
        body = {
            "snippet": {
                "title": request.script.title,
                "description": request.script.description,
                "tags": tags,
                "categoryId": settings.category_id,
            },
            "status": {
                "privacyStatus": settings.privacy,
                "selfDeclaredMadeForKids": settings.made_for_kids,
                # Disclose AI voice / generated content.
                "containsSyntheticMedia": settings.contains_synthetic_media,
            },
        }
        media = MediaFileUpload(
            str(request.video_path), mimetype="video/mp4", chunksize=-1, resumable=True
        )
        insert = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        while response is None:
            _, response = insert.next_chunk()
        video_id = response["id"]
        return UploadResult(
            video_id=video_id,
            url=f"https://youtu.be/{video_id}",
            privacy=settings.privacy,
        )
