import random
from dataclasses import replace

import pytest

from youtubeslop.templates import TemplateError, Voice, find_template, load_template


def test_example_template_loads(example_template_path):
    t = load_template(example_template_path)
    assert t.id == "gameplay_story"
    assert t.resolution == (1080, 1920)
    assert t.background.kind == "footage"
    assert t.upload.privacy == "private"
    assert len(t.topics) > 1 and len(t.voices) > 1 and len(t.moods) > 1


def test_wordle_template_loads():
    t = load_template(find_template("wordle_daily"))
    assert t.background.kind == "puzzle_agent"
    assert t.background.agent == "wordle"


def test_same_seed_same_choices(example_template_path):
    t = load_template(example_template_path)
    a = t.choose(random.Random(7))
    b = t.choose(random.Random(7))
    assert a == b
    assert t.min_seconds <= a.target_seconds <= t.max_seconds


def test_choices_vary_across_seeds(example_template_path):
    t = load_template(example_template_path)
    topics = {t.choose(random.Random(seed)).topic for seed in range(30)}
    assert len(topics) > 1


def test_voice_id_from_env(monkeypatch):
    monkeypatch.setenv("MY_VOICE", "abc123")
    assert Voice("x", "${MY_VOICE}").resolved_id() == "abc123"


def test_missing_voice_env_is_clear(monkeypatch):
    monkeypatch.delenv("NOPE_VOICE", raising=False)
    with pytest.raises(TemplateError, match="not set"):
        Voice("x", "${NOPE_VOICE}").resolved_id()


def test_bad_format_rejected(tmp_path, example_template_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text(example_template_path.read_text().replace("format: vertical", "format: square"))
    with pytest.raises(TemplateError, match="format"):
        load_template(bad)


def test_story_prompt_fills_placeholders(example_template_path):
    from youtubeslop.script.base import ScriptRequest

    t = load_template(example_template_path)
    v = replace(t.choose(random.Random(1)), target_words=123)
    prompt = ScriptRequest(t, v).user_prompt()
    assert "123 words" in prompt and v.topic in prompt and "{" not in prompt
