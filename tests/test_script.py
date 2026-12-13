import json

from youtubeslop.script.anthropic_writer import parse_script


def test_parse_script_trims_and_caps_title():
    raw = json.dumps(
        {"narration": " Hello. ", "title": "t" * 150, "description": "d", "tags": ["a", " ", "b "]}
    )
    script = parse_script(raw)
    assert script.narration == "Hello."
    assert len(script.title) == 100
    assert script.tags == ["a", "b"]
