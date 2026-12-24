"""Regression tests for report export via the chat paths.

The chat UI sends every message (including "generate a docx report") to
/chat/stream. Report intent must be handled there so the rendered file lands
in settings.report_dir, matching what the sidebar "Open reports folder"
button opens. This file pins that contract.
"""
import io
import os
import re

import pytest
from fastapi.testclient import TestClient

from core import progress
from core.config import settings

FAKE_REPORT = {
    "title": "Stub Security Assessment",
    "client_context": "Stub context",
    "scope": "Stub scope",
    "executive_summary": "Stub finding: verify with a real model",
    "findings": [
        {
            "title": "Stub finding",
            "severity": "Medium",
            "description": "Stub finding: verify with a real model",
            "evidence": "stub",
            "source_file": None,
            "framework": "NIST_CSF",
            "control_id": "PR.PS",
            "remediation": "Load a real model and re-run.",
        }
    ],
    "overall_risk_rating": "Medium",
    "recommendations_summary": ["Load a real model and re-run."],
    "diagram": None,
}


def _make_engagement(client: TestClient, client_name: str, name: str) -> dict:
    resp = client.post(
        "/engagements", json={"client_name": client_name, "engagement_name": name}
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def _upload(client: TestClient, engagement_id: str, text: str, filename: str = "doc.txt") -> None:
    resp = client.post(
        "/upload",
        files={"file": (filename, io.BytesIO(text.encode()), "text/plain")},
        data={"engagement_id": engagement_id},
    )
    assert resp.status_code == 200, resp.text


def _reports_before() -> set:
    return set(os.listdir(settings.report_dir))


@pytest.fixture(autouse=True)
def stub_llm(monkeypatch):
    async def fake_chat(messages, temperature=0.2, json_mode=False):
        system_content = messages[0]["content"] if messages else ""
        if "ONE batch of excerpts" in system_content:
            return '{"key_points": [], "findings": []}'
        if "already reviewed a client's real document set" in system_content:
            import json
            return json.dumps(FAKE_REPORT)
        if json_mode:
            import json
            return json.dumps(FAKE_REPORT)
        return "This is a stub conversational reply from Fortis."

    async def fake_chat_stream(messages, temperature=0.2):
        text = await fake_chat(messages, temperature, json_mode=False)
        for word in text.split(" "):
            yield word + " "

    monkeypatch.setattr("core.analysis.chat", fake_chat)
    monkeypatch.setattr("core.routers.chat.chat", fake_chat)
    monkeypatch.setattr("core.routers.chat.chat_stream", fake_chat_stream)


@pytest.fixture
def client():
    from server.app import app as server_app

    with TestClient(server_app) as c:
        yield c


# ---- /chat/stream (what the chat UI actually calls) ------------------------

@pytest.mark.parametrize("fmt,suffix,check", [
    ("docx", ".docx", lambda b: b[:2] == b"PK"),
    ("pptx", ".pptx", lambda b: b[:2] == b"PK"),
    ("pdf", ".pdf", lambda b: b[:4] == b"%PDF"),
])
def test_stream_report_request_writes_file_to_report_dir(client, fmt, suffix, check):
    eng = _make_engagement(client, "Chat Export Co", f"Stream {fmt}")
    _upload(client, eng["id"], "password=hunter2\n")

    before = _reports_before()
    resp = client.post(
        "/chat/stream",
        json={"engagement_id": eng["id"], "message": f"generate a {fmt} report"},
    )
    assert resp.status_code == 200
    body = resp.text
    assert "Security report generated" in body

    new = set(os.listdir(settings.report_dir)) - before
    assert len(new) == 1, f"expected exactly one new report file, got {new}"
    filename = new.pop()
    assert filename.endswith(suffix), filename
    with open(os.path.join(settings.report_dir, filename), "rb") as f:
        assert check(f.read(4))

    m = re.search(r"\(/report/download/([^)]+)\)", body)
    assert m and m.group(1) == filename


def test_stream_report_request_format_selection(client):
    eng = _make_engagement(client, "Chat Export Co", "Format Select")
    _upload(client, eng["id"], "password=hunter2\n")
    for text, fmt in (
        ("generate a pdf report", ".pdf"),
        ("build a pptx deck report", ".pptx"),
        ("generate a report", ".docx"),
    ):
        before = _reports_before()
        resp = client.post("/chat/stream", json={"engagement_id": eng["id"], "message": text})
        assert resp.status_code == 200
        new = set(os.listdir(settings.report_dir)) - before
        assert len(new) == 1 and new.pop().endswith(fmt), (text, new)


def test_stream_report_placeholder_warning_in_stub_mode(client, monkeypatch):
    """In stub mode the chat surfaces explain the gate conversationally instead
    of erroring; no report file is written."""
    import core.report_intent as ri

    monkeypatch.setattr(ri, "is_stub_backend", lambda: True)
    eng = _make_engagement(client, "Chat Export Co", "Stub Warn")
    _upload(client, eng["id"], "password=hunter2\n")
    before = _reports_before()
    resp = client.post(
        "/chat/stream",
        json={"engagement_id": eng["id"], "message": "generate a report"},
    )
    body = resp.text
    assert resp.status_code == 200
    assert "placeholder" in body.lower()
    assert "Model" in body and "download" in body.lower()
    assert set(os.listdir(settings.report_dir)) - before == set(), "no file must be written in stub mode"


def test_stream_summary_question_is_chat_not_report(client, monkeypatch):
    """'Make a summary of this document' is a chat request; it must not render
    a report file or consume the LLM budget for a report pass."""
    import core.routers.chat as chat_router

    eng = _make_engagement(client, "Chat Export Co", "Summary Chat")
    _upload(client, eng["id"], "password=hunter2\n")
    calls = []

    async def boom(*a, **k):
        calls.append(1)
        return "This is a stub conversational reply from Fortis."

    monkeypatch.setattr(chat_router, "generate_report_result", boom)
    resp = client.post(
        "/chat/stream",
        json={"engagement_id": eng["id"], "message": "make a summary of this document"},
    )
    assert resp.status_code == 200
    assert not calls, "summary request must not hit the report pipeline"


# ---- /chat non-streaming parity -------------------------------------------

def test_chat_report_request_writes_file(client):
    eng = _make_engagement(client, "Chat Export Co", "Non Stream")
    _upload(client, eng["id"], "password=hunter2\n")
    before = _reports_before()
    resp = client.post("/chat", json={"engagement_id": eng["id"], "message": "generate a report"})
    assert resp.status_code == 200
    assert "Security report generated" in resp.json()["reply"]
    new = set(os.listdir(settings.report_dir)) - before
    assert len(new) == 1 and new.pop().endswith(".docx")


# ---- /report slash command --------------------------------------------------
def test_report_slash_command_generates_and_downloads(client):
    eng = _make_engagement(client, "Slash Co", "Slash Report")
    _upload(client, eng["id"], "password=hunter2\n")
    resp = client.post("/engagements/active", json={"user_id": "local", "engagement_id": eng["id"]})
    assert resp.status_code == 200
    try:
        before = _reports_before()
        resp = client.post("/api/command", json={"text": "/report pdf"})
        assert resp.status_code == 200
        text = resp.json()["text"]
        assert "Security report generated" in text
        new = set(os.listdir(settings.report_dir)) - before
        assert len(new) == 1 and new.pop().endswith(".pdf")
    finally:
        client.delete("/engagements/active/local")


# ---- error surfaces ----------------------------------------------------------

def test_stream_report_without_documents_is_friendly_error(client):
    eng = _make_engagement(client, "Chat Export Co", "No Docs")
    resp = client.post(
        "/chat/stream",
        json={"engagement_id": eng["id"], "message": "generate a report"},
    )
    assert resp.status_code == 400
    assert "No documents have been uploaded" in resp.text


def test_stream_report_placeholder_gate_without_allow_stub(client, monkeypatch):
    import core.report_intent as ri

    monkeypatch.setattr(ri, "is_stub_backend", lambda: True)
    eng = _make_engagement(client, "Chat Export Co", "Gate")
    _upload(client, eng["id"], "password=hunter2\n")
    resp = client.post(
        "/chat/stream",
        json={"engagement_id": eng["id"], "message": "generate a report"},
    )
    assert resp.status_code == 200
    assert "placeholder" in resp.text.lower()
    resp2 = client.post(
        "/chat",
        json={"engagement_id": eng["id"], "message": "generate a report"},
    )
    assert resp2.status_code == 200
    assert "placeholder" in resp2.json()["reply"].lower()
    before = _reports_before()
    resp3 = client.post(
        "/chat/stream",
        json={"engagement_id": eng["id"], "message": "generate a report"},
    )
    assert resp3.status_code == 200
    assert set(os.listdir(settings.report_dir)) - before == set()


def test_chat_report_engagement_not_found_404():
    from server.app import app as server_app

    with TestClient(server_app) as client:
        resp = client.post("/chat", json={"engagement_id": "nonexistent", "message": "generate a report"})
        assert resp.status_code == 404


def test_invalid_report_format_via_chat_returns_400(client):
    eng = _make_engagement(client, "Chat Export Co", "Bad Fmt")
    _upload(client, eng["id"], "password=hunter2\n")
    # detector never selects an unsupported format, but the shared builder
    # must still reject one if a caller passes it directly
    from core.routers.report import generate_report_result

    result = __import__("asyncio").run(
        generate_report_result(eng["id"], "xlsx", "")
    )
    assert "error" in result and "format must be one of" in result["error"]
    assert result["status"] == 400


# ---- detection parity ---------------------------------------------------------

def test_detect_report_request_matrix():
    from core.report_intent import detect_report_request

    assert detect_report_request("generate a report") == "docx"
    assert detect_report_request("export a PDF write-up") == "pdf"
    assert detect_report_request("make a pptx deck") == "pptx"
    assert detect_report_request("produce the powerpoint presentation") == "pptx"
    assert detect_report_request("please summarize the risks in this doc") is None
    assert detect_report_request("what is XSS?") is None
    assert detect_report_request("hello") is None
    assert detect_report_request("make a summary of this document") is None
    assert detect_report_request("") is None
    assert detect_report_request(None) is None


# ---- a question sent together with a report request -------------------------

def test_split_report_message_matrix():
    from core.report_intent import split_report_message as split

    assert split("Which firewall rule is the biggest risk? Also generate a PDF report.") == (
        "generate a PDF report.", "Which firewall rule is the biggest risk?")
    assert split("Which rule is the biggest risk and generate a pdf report") == (
        "generate a pdf report", "Which rule is the biggest risk")
    assert split("Generate a PDF report and then explain the worst IAM issue") == (
        "Generate a PDF report", "explain the worst IAM issue")
    assert split("Generate a docx report, and what is SNMP?") == ("Generate a docx report", "what is SNMP?")
    for text in (
        "generate a report",
        "Generate a report. Focus on the IAM policy.",
        "Can you generate a PDF report?",
        "Generate a report on how the firewall is configured",
        "Create a report that lists the IAM issues and is short",
        "Write a report on the IAM issues and how to fix them",
    ):
        assert split(text) == (text, None), text


def _record_chat(monkeypatch):
    import core.routers.chat as chat_router
    seen = []

    async def stream(messages, temperature=0.2):
        seen.append(messages[-1]["content"])
        for word in "The biggest risk is permit ip any any.".split(" "):
            yield word + " "

    async def nonstream(messages, temperature=0.2, json_mode=False):
        seen.append(messages[-1]["content"])
        return "The biggest risk is permit ip any any."

    monkeypatch.setattr(chat_router, "chat_stream", stream)
    monkeypatch.setattr(chat_router, "chat", nonstream)
    return seen


def _record_report_focus(monkeypatch):
    import core.routers.chat as chat_router
    real, focus = chat_router.generate_report_result, []

    async def wrapped(engagement_id, fmt, focus_text="", allow_stub=False):
        focus.append(focus_text)
        return await real(engagement_id, fmt, focus_text, allow_stub)

    monkeypatch.setattr(chat_router, "generate_report_result", wrapped)
    return focus


MIXED = "Which firewall rule is the biggest risk? Also generate a PDF report."


@pytest.mark.parametrize("path", ["/chat/stream", "/chat"])
def test_question_with_report_request_gets_both(client, monkeypatch, path):
    seen, focus = _record_chat(monkeypatch), _record_report_focus(monkeypatch)
    eng = _make_engagement(client, "Chat Export Co", f"Mixed {path}")
    _upload(client, eng["id"], "permit ip any any\n")
    before = _reports_before()
    resp = client.post(path, json={"engagement_id": eng["id"], "message": MIXED})
    assert resp.status_code == 200
    body = resp.text if path == "/chat/stream" else resp.json()["reply"]
    assert body.index("biggest risk is permit ip any any") < body.index("Security report generated")
    new = set(os.listdir(settings.report_dir)) - before
    assert len(new) == 1 and new.pop().endswith(".pdf")
    assert any("Which firewall rule is the biggest risk?" in s and "generate a PDF report" not in s for s in seen)
    assert focus == ["generate a PDF report."]
    turns = client.get(f"/chat/history/{eng['id']}").json()["turns"]
    assert turns[-2]["content"] == MIXED and "Security report generated" in turns[-1]["content"]


def test_question_still_answered_when_report_fails(client, monkeypatch):
    _record_chat(monkeypatch)
    eng = _make_engagement(client, "Chat Export Co", "Mixed No Docs")
    resp = client.post("/chat/stream", json={"engagement_id": eng["id"], "message": MIXED})
    assert resp.status_code == 200
    assert "biggest risk is permit ip any any" in resp.text
    assert "Report generation failed" in resp.text and "No documents have been uploaded" in resp.text


def test_report_only_request_is_unchanged(client, monkeypatch):
    seen, focus = _record_chat(monkeypatch), _record_report_focus(monkeypatch)
    eng = _make_engagement(client, "Chat Export Co", "Report Only")
    _upload(client, eng["id"], "permit ip any any\n")
    resp = client.post("/chat/stream", json={"engagement_id": eng["id"], "message": "Generate a report. Focus on the ACL."})
    assert resp.status_code == 200
    assert resp.text.startswith("**Security report generated**")
    assert seen == [] and focus == ["Generate a report. Focus on the ACL."]


def test_report_still_made_when_the_answer_fails(client, monkeypatch):
    import core.routers.chat as chat_router

    async def failing(messages, temperature=0.2):
        raise RuntimeError("Requested tokens (8310) exceed context window of 8192")
        yield ""

    monkeypatch.setattr(chat_router, "chat_stream", failing)
    eng = _make_engagement(client, "Chat Export Co", "Mixed Answer Fails")
    _upload(client, eng["id"], "permit ip any any\n")
    resp = client.post("/chat/stream", json={"engagement_id": eng["id"], "message": MIXED})
    assert resp.status_code == 200
    assert resp.text.index("Could not answer the question") < resp.text.index("Security report generated")


@pytest.mark.parametrize("text", [
    "What should I write in the report?",
    "How do I export a PDF report?",
    "Should I generate a report now?",
    "Why does the report say High?",
])
def test_question_about_a_report_is_not_a_request(text):
    from core.report_intent import detect_report_request
    assert detect_report_request(text) is None


@pytest.mark.parametrize("text,fmt", [
    ("Can you generate a PDF report?", "pdf"),
    ("Could you write a report on the IAM issues?", "docx"),
    ("Is it possible to generate a report?", "docx"),
    ("What is the top risk and generate a pdf report", "pdf"),
])
def test_polite_and_mixed_requests_are_still_reports(text, fmt):
    from core.report_intent import detect_report_request
    assert detect_report_request(text) == fmt
