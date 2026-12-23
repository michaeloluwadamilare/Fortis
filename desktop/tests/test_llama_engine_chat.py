"""Regression tests for the llama engine's chat() max_tokens handling.

A closure-assignment bug (commit ba0d45f) made max_tokens closure-local in
run(), so every llama-backend chat() call raised UnboundLocalError on the
first read. These tests pin the default resolution and passthrough without
loading a real model and without any async pytest plugin (plain asyncio.run).
"""
import asyncio

import pytest

import engine.llama_engine as llama_engine

THINK_OPEN = "<" + "think" + ">"
THINK_CLOSE = "</" + "think" + ">"


def _chunks(pieces, finish="stop"):
    """Stream chunks in llama-cpp's shape; the last one carries finish_reason."""
    for p in pieces:
        yield {"choices": [{"delta": {"content": p}, "finish_reason": None}]}
    yield {"choices": [{"delta": {}, "finish_reason": finish}]}


class _FakeLLM:
    def __init__(self, record: list, content: str = "ok"):
        self._record = record
        self._content = content

    def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
        self._record.append({"max_tokens": max_tokens, "temperature": temperature, "stream": stream})
        if stream:
            return _chunks([self._content])
        return {"choices": [{"message": {"content": self._content}}]}


@pytest.fixture
def fake_model(monkeypatch):
    record = []
    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", {"model": _FakeLLM(record), "path": "fake.gguf"})
    return record


def test_default_plain_chat_uses_rest_of_context(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}]))
    assert fake_model[0]["max_tokens"] == -1


def test_default_json_mode_uses_3072(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], json_mode=True))
    assert fake_model[0]["max_tokens"] == 3072


def test_explicit_max_tokens_is_passed_through(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], max_tokens=512))
    assert fake_model[0]["max_tokens"] == 512


def test_explicit_max_tokens_zero_is_respected_not_defaulted(fake_model):
    asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], max_tokens=0))
    assert fake_model[0]["max_tokens"] == 0


def test_json_mode_content_is_extracted(fake_model):
    payload = "Sure! ```json\n" + '{"ok": true}' + "\n```"

    class _JsonLLM:
        def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
            return {"choices": [{"message": {"content": payload}}]}

    llama_engine._STATE["model"] = _JsonLLM()
    out = asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], json_mode=True))
    assert out == '{"ok": true}'


def test_reasoning_fences_are_stripped(fake_model):
    payload = THINK_OPEN + " pondering hard " + THINK_CLOSE + "\nThe answer is 42."
    llama_engine._STATE["model"] = _FakeLLM([], payload)
    out = asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}]))
    assert out == "The answer is 42."


def test_truncated_reply_logs_a_warning(monkeypatch, caplog):
    class _TruncLLM:
        def create_chat_completion(self, **kwargs):
            return {
                "choices": [{"message": {"content": '{"title": "t", "findings": [{'}, "finish_reason": "length"}],
                "usage": {"prompt_tokens": 7600, "completion_tokens": 592},
            }

    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", {"model": _TruncLLM(), "path": "fake.gguf"})
    with caplog.at_level("WARNING", logger="engine.llama_engine"):
        asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}], json_mode=True))
    assert "Reply truncated" in caplog.text
    assert "7600" in caplog.text


# ---- Enhancement 2: no fixed reply cap, loop guard, visible notes ----------

class _ScriptedLLM:
    """Streams the given pieces and counts how many were consumed."""
    def __init__(self, pieces, finish="stop"):
        self.pieces, self.finish, self.consumed, self.calls = pieces, finish, 0, []

    def create_chat_completion(self, messages, max_tokens, temperature, stop, stream=False):
        self.calls.append(max_tokens)
        def gen():
            for chunk in _chunks(self.pieces, self.finish):
                self.consumed += 1
                yield chunk
        return gen()


def _use(monkeypatch, llm):
    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", {"model": llm, "path": "fake.gguf"})


def _stream(messages):
    async def collect():
        return [p async for p in llama_engine.chat_stream(messages)]
    return asyncio.run(collect())


def test_is_looping_catches_short_and_long_repeats():
    assert llama_engine.is_looping("Intro text. " + ":2023" * 200)
    assert llama_engine.is_looping("x" * 50 + ("A paragraph that the model repeats word for word. " * 20))


def test_is_looping_ignores_normal_text_and_tables():
    prose = " ".join(f"Finding {i}: rule {i * 7} allows port {1000 + i} from any source." for i in range(40))
    table = "| ID | Issue | Severity |\n|---|---|---|\n" + "".join(f"| F{i} | Issue number {i} | High |\n" for i in range(40))
    assert not llama_engine.is_looping(prose)
    assert not llama_engine.is_looping(table)
    assert not llama_engine.is_looping(":2023" * 50)  # under the 600-char span


def test_stream_uses_rest_of_context(monkeypatch):
    llm = _ScriptedLLM(["Short ", "answer."])
    _use(monkeypatch, llm)
    assert "".join(_stream([{"role": "user", "content": "hi"}])) == "Short answer."
    assert llm.calls == [-1]


def test_loop_is_stopped_early_with_a_note(monkeypatch, caplog):
    llm = _ScriptedLLM(["Start. "] + [":2023"] * 2000, finish="length")
    _use(monkeypatch, llm)
    with caplog.at_level("WARNING", logger="engine.llama_engine"):
        out = asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}]))
    assert out.endswith(llama_engine.LOOP_NOTE.strip())
    assert llm.consumed < 200  # stopped long before the 2000 pieces
    assert "repetition loop" in caplog.text


def test_cut_off_reply_gets_a_visible_note(monkeypatch, caplog):
    _use(monkeypatch, _ScriptedLLM(["Enforce TLS 1."], finish="length"))
    with caplog.at_level("WARNING", logger="engine.llama_engine"):
        pieces = _stream([{"role": "user", "content": "hi"}])
    assert pieces[-1] == llama_engine.CUT_OFF_NOTE
    assert "Reply truncated" in caplog.text


def test_complete_reply_has_no_note(monkeypatch):
    _use(monkeypatch, _ScriptedLLM(["All done."]))
    assert asyncio.run(llama_engine.chat([{"role": "user", "content": "hi"}])) == "All done."


def test_stream_stops_generating_when_reader_goes_away(monkeypatch):
    import time

    class _SlowLLM(_ScriptedLLM):
        def create_chat_completion(self, *a, **k):
            inner = super().create_chat_completion(*a, **k)
            def gen():
                for chunk in inner:
                    time.sleep(0.002)
                    yield chunk
            return gen()

    llm = _SlowLLM([f"word{i} " for i in range(3000)])
    _use(monkeypatch, llm)

    async def read_three_then_leave():
        agen = llama_engine.chat_stream([{"role": "user", "content": "hi"}])
        for _ in range(3):
            await agen.__anext__()
        await agen.aclose()
        await asyncio.sleep(0.2)

    asyncio.run(read_three_then_leave())
    assert llm.consumed < 500
