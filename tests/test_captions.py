from youtubeslop.captions import ass_time, build_ass, chunk_words
from youtubeslop.models import WordTiming
from youtubeslop.templates import Captions
from youtubeslop.tts.base import words_from_characters


def _words(text: str, step: float = 0.5):
    return [WordTiming(w, i * step, i * step + 0.4) for i, w in enumerate(text.split())]


def test_ass_time_format():
    assert ass_time(0) == "0:00:00.00"
    assert ass_time(61.257) == "0:01:01.26"
    assert ass_time(3725.5) == "1:02:05.50"


def test_chunks_respect_size_and_punctuation():
    chunks = chunk_words(_words("one two three four. five six"), 3)
    assert [[w.word for w in c] for c in chunks] == [
        ["one", "two", "three"],
        ["four."],
        ["five", "six"],
    ]


def test_build_ass_has_one_line_per_chunk():
    ass = build_ass(_words("a b c d e f g"), Captions(words_per_chunk=3), (1080, 1920))
    dialogue = [line for line in ass.splitlines() if line.startswith("Dialogue:")]
    assert len(dialogue) == 3
    assert "PlayResX: 1080" in ass
    assert dialogue[0].endswith("A B C")


def test_braces_are_escaped():
    ass = build_ass(_words("{bad} word"), Captions(), (1080, 1920))
    assert "(BAD) WORD" in ass.split("[Events]")[1]


def test_words_from_characters():
    text = "Hi there"
    starts = [i * 0.1 for i in range(len(text))]
    ends = [s + 0.1 for s in starts]
    words = words_from_characters(list(text), starts, ends)
    assert [w.word for w in words] == ["Hi", "there"]
    assert words[0].start == 0.0 and round(words[1].end, 2) == 0.8
