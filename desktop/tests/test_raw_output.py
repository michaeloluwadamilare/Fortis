import asyncio
import json
import os

import pytest

from core import analysis
from core.config import settings

VALID = {
    "title": "Firewall review",
    "client_context": "c",
    "scope": "s",
    "executive_summary": "e",
    "findings": [{
        "title": "Default SNMP community",
        "severity": "Medium",
        "description": "d",
        "evidence": "snmp_community: public",
        "remediation": "r",
    }],
    "overall_risk_rating": "Medium",
    "recommendations_summary": ["r"],
}


@pytest.fixture
def small_engagement(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "report_dir", str(tmp_path))
    monkeypatch.setattr(analysis.vectorstore, "list_engagement_files", lambda eid: ["fw.txt"])
    monkeypatch.setattr(analysis.vectorstore, "get_document_chunks", lambda eid, f: ["snmp_community: public"])
    monkeypatch.setattr(analysis, "_framework_context_block", lambda tokens: "")
    monkeypatch.setattr(analysis, "_engagement_header", lambda eid: "")
    return tmp_path


def _saved(tmp_path):
    raw_dir = tmp_path / "raw"
    files = sorted(os.listdir(raw_dir))
    assert len(files) == 1
    assert files[0].startswith("eng1_")
    return json.loads((raw_dir / files[0]).read_text())


def test_raw_output_saved_for_successful_report(monkeypatch, small_engagement):
    reply = json.dumps(VALID)

    async def fake_chat(messages, **kwargs):
        return reply

    monkeypatch.setattr(analysis, "chat", fake_chat)
    asyncio.run(analysis.generate_security_report("eng1"))

    saved = _saved(small_engagement)
    assert saved["outcome"] == "ok"
    assert saved["calls"][0]["stage"] == "flat"
    assert saved["calls"][0]["raw"] == reply


def test_raw_output_saved_when_validation_fails(monkeypatch, small_engagement):
    bad = dict(VALID, overall_risk_rating="Severe")

    async def fake_chat(messages, **kwargs):
        return json.dumps(bad)

    monkeypatch.setattr(analysis, "chat", fake_chat)
    with pytest.raises(Exception):
        asyncio.run(analysis.generate_security_report("eng1"))

    saved = _saved(small_engagement)
    assert saved["outcome"].startswith("error:")
    assert "Severe" in saved["calls"][0]["raw"]


def test_raw_output_records_parse_errors(monkeypatch, small_engagement):
    async def fake_chat(messages, **kwargs):
        return "not json at all"

    monkeypatch.setattr(analysis, "chat", fake_chat)
    with pytest.raises(ValueError):
        asyncio.run(analysis.generate_security_report("eng1"))

    saved = _saved(small_engagement)
    assert len(saved["calls"]) == 2
    assert all("parse_error" in c for c in saved["calls"])
