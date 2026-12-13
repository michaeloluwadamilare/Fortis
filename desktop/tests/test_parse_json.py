import json

from core.analysis import _parse_json_response

# Shape of the real Qwen2.5-Coder reply that was rejected as malformed:
# valid JSON whose diagram string contains its own ``` fence.
REPLY = {
    "title": "Firewall Configuration Review",
    "findings": [],
    "diagram": "TD\n\n```mermaid\ngraph TD\n    A[Firewall] --> B[Weak Encryption]\n```",
}


def test_valid_json_with_fence_inside_a_string_value():
    data = _parse_json_response(json.dumps(REPLY, indent=2))
    assert data["title"] == "Firewall Configuration Review"


def test_whole_reply_wrapped_in_json_fence():
    data = _parse_json_response("```json\n" + json.dumps(REPLY) + "\n```")
    assert data["title"] == "Firewall Configuration Review"


def test_plain_fence_wrapper_and_surrounding_whitespace():
    data = _parse_json_response('\n  ```\n{"title": "t", "findings": []}\n```  \n')
    assert data["title"] == "t"


def test_trailing_comma_is_tolerated():
    data = _parse_json_response('{"title": "t", "findings": [1, 2,],}')
    assert data["findings"] == [1, 2]
