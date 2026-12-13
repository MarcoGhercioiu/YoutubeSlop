# YoutubeSlop

A template-driven builder that writes, voices, renders and uploads YouTube videos with as
little hand work as possible.

Each kind of video is one **template** (a YAML file in `templates/`). A template names the
background, the target length, the caption style, the upload settings, and *pools* of
topics, voices, moods and title styles. Every run picks one item from each pool, so videos
from the same template differ in story, voice and tone instead of repeating.

## How a run works

```
template ─► 1. choose  ─► 2. script ─► 3. voice ─► 4. render ─► 5. upload
            topic, voice,   narration,   speech +     background    YouTube,
            mood, length    title, tags  word timings + captions    private first
```

| Step | Module | Default provider | Swap it by |
|---|---|---|---|
| 1. Choose | `templates.py` | random pick from the template's pools (`--seed` to repeat) | editing the template |
| 2. Script | `script/` | Claude API (`claude-opus-5-5`, structured JSON output) | `SCRIPT_PROVIDER` |
| 3. Voice | `tts/` | ElevenLabs, with per-character timings turned into word timings | `TTS_PROVIDER` |
| 4. Render | `render/`, `captions.py`, `footage.py` | FFmpeg: random stretch of footage, cropped to size, captions burned in | `providers.py` |
| 5. Upload | `upload/` | YouTube Data API v3, OAuth desktop client | `UPLOADER` |

Each step sits behind a small `Protocol` (`ScriptWriter`, `TextToSpeech`, `Renderer`,
`Uploader`), and `providers.py` builds them from settings. Adding a provider means one new
class and one branch in `providers.py`; the pipeline doesn't change.

Every run writes a folder under `output/<template>/<time>-<topic>/` with `script.json`,
`voice.mp3`, `captions.ass`, `video.mp4` and `manifest.json` (what was picked and where it
was uploaded).

### Templates included

- **`gameplay_story`**: an original short story read over background gameplay footage, in
  Shorts format. Put your own clips in `assets/backgrounds/minecraft/`.
- **`wordle_daily`** (placeholder): an agent plays a Wordle-style puzzle while the screen is
  recorded, and the narration is written from its moves. The agent isn't built yet; the
  planned design is in `src/youtubeslop/agents/wordle.py`. Only steps 2 and 4 change for it.

## Setup

Needs Python 3.11+ and FFmpeg (`brew install ffmpeg`, `apt install ffmpeg`, or
`winget install ffmpeg`).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env             # then fill in .env
```

Try it with no accounts at all. A dry run uses an offline placeholder script and a tone in
place of a voice, renders a real video and uploads nothing:

```bash
youtubeslop templates                      # list templates
youtubeslop run gameplay_story --dry-run   # needs at least one clip in the footage folder
```

## Accounts and keys needed for a real run

`.env` holds every secret and is gitignored. Never commit it, and never paste keys into a
template.

1. **Claude API** (script writing). Run `ant auth login` to sign in with a Claude Console
   account, or create an API key in the Console and set `ANTHROPIC_API_KEY`.
2. **ElevenLabs** (voice). Create an API key and set `ELEVENLABS_API_KEY`. Pick voices you
   like from the voice library and put their voice IDs in `ELEVENLABS_VOICE_STORYTELLER`,
   `ELEVENLABS_VOICE_CALM` and `ELEVENLABS_VOICE_HYPE` (templates refer to these names).
   Timed audio needs a plan that includes API access.
3. **YouTube upload** (one-time OAuth setup):
   1. In Google Cloud Console, create a project and enable **YouTube Data API v3**.
   2. Set up the OAuth consent screen (External, Testing is fine) and add your own Google
      account as a test user.
   3. Create an **OAuth client ID** of type **Desktop app** and download the JSON to
      `.secrets/client_secret.json` (gitignored).
   4. Run `youtubeslop auth-youtube`. A browser opens; sign in with the account that owns
      the channel. The token is saved to `.secrets/youtube_token.json` for later runs.

   Uploads from unverified API projects may be locked to private until the project passes
   Google's audit, which is fine while testing. The API quota allows only a handful of
   uploads a day by default.

Then:

```bash
youtubeslop run gameplay_story              # write, voice, render, upload as private
youtubeslop run gameplay_story --no-upload  # everything except the upload
youtubeslop run gameplay_story --seed 42    # repeat the same random picks
```

## Adding a template

Copy `templates/gameplay_story.yaml`, give it a new `id`, and change the pools. The story
prompt can use `{topic}`, `{mood}`, `{mood_direction}`, `{target_words}` and
`{target_seconds}`. Mood entries also set the voice's `stability` (lower is more
expressive) and `style`.

## Staying monetizable

YouTube limits monetization for mass-produced, repetitive content. The templates are built
to vary story, voice, mood and title on every run, and uploads start private so each video
gets a look before it goes public. Uploads also set YouTube's "altered or synthetic content"
flag, since the voice is generated. Use background footage you have the rights to.

## Tests

```bash
pytest          # the end-to-end test generates its own footage and needs FFmpeg
ruff check src tests
```
