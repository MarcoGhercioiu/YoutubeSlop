"""Build burned-in captions (ASS subtitles) from word timings."""

from __future__ import annotations

from collections.abc import Iterable

from .models import WordTiming
from .templates import Captions


def chunk_words(words: list[WordTiming], size: int) -> list[list[WordTiming]]:
    """Split words into caption chunks of at most `size`, breaking early after punctuation."""
    chunks: list[list[WordTiming]] = []
    current: list[WordTiming] = []
    for word in words:
        current.append(word)
        if len(current) >= size or word.word.endswith((".", "!", "?", ",", ";", ":")):
            chunks.append(current)
            current = []
    if current:
        chunks.append(current)
    return chunks


def ass_time(seconds: float) -> str:
    """Format seconds as ASS time, H:MM:SS.cc."""
    centis = max(0, round(seconds * 100))
    h, rem = divmod(centis, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _escape(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")


def build_ass(words: Iterable[WordTiming], style: Captions, resolution: tuple[int, int]) -> str:
    width, height = resolution
    # ASS alignment: 5 = middle centre, 2 = bottom centre.
    alignment = 5 if style.position == "middle" else 2
    margin_v = 0 if style.position == "middle" else int(height * 0.12)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{style.font},{style.font_size},&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,{alignment},60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    chunks = chunk_words(list(words), style.words_per_chunk)
    for i, chunk in enumerate(chunks):
        start = chunk[0].start
        # Hold each caption until the next one starts so the screen never flickers empty.
        end = chunks[i + 1][0].start if i + 1 < len(chunks) else chunk[-1].end
        text = _escape(" ".join(w.word for w in chunk)).upper()
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Caption,,0,0,0,,{text}")
    return header + "\n".join(lines) + "\n"
