"""
Tests for structured output detection, validation, and retry logic.
"""
import asyncio
import os

import pytest

from core.structured import (
    detect_structured_output_request,
    FORMAT_INSTRUCTIONS,
    REPAIR_INSTRUCTIONS,
    extract_mermaid_blocks,
    is_valid_mermaid,
    reply_has_valid_diagram,
    is_valid_gfm_table,
)

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures", "structured")


# ---- Intent detection ----------------------------------------------------

@pytest.mark.parametrize("text,expected_intent", [
    ("draw a diagram of the network", "diagram"),
    ("show the topology", "diagram"),
    ("flow chart of the attack path", "diagram"),
    ("visualize the architecture", "diagram"),
    ("compare findings in a table", "table"),
    ("give me a matrix of hosts vs vulnerabilities", "table"),
    ("bar chart of severities", "table"),
    ("what is XSS", None),
    ("summarize the report", None),
])
def test_detect_structured_output_request(text, expected_intent):
    assert detect_structured_output_request(text) == expected_intent


# ---- Mermaid validation over fixtures ------------------------------------

@pytest.mark.parametrize("filename,expected_valid", [
    ("valid_flowchart_td.mmd", True),
    ("valid_flowchart_lr.mmd", True),
    ("valid_sequence.mmd", True),
    ("invalid_shape_syntax.mmd", False),
    ("invalid_unbalanced.mmd", False),
])
def test_is_valid_mermaid_fixtures(filename, expected_valid):
    path = os.path.join(FIXTURES_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    assert is_valid_mermaid(content) == expected_valid


def test_reply_has_valid_diagram_with_fences():
    valid_block = """```mermaid
flowchart LR
    A["Node A"] --> B["Node B"]
```"""
    assert reply_has_valid_diagram(valid_block) is True

    invalid_block = """```mermaid
flowchart LR
    A["Node A" --> B["Node B"]
```"""
    assert reply_has_valid_diagram(invalid_block) is False

    no_block = "Just plain text without any mermaid fences"
    assert reply_has_valid_diagram(no_block) is False


def test_extract_mermaid_blocks():
    reply = """Here is the diagram:
```mermaid
flowchart TD
    A --> B
```
And some more text.
```mermaid
sequenceDiagram
    A->>B: Hello
```"""
    blocks = extract_mermaid_blocks(reply)
    assert len(blocks) == 2
    assert "flowchart TD" in blocks[0]
    assert "sequenceDiagram" in blocks[1]


# ---- GFM table validation over fixtures ----------------------------------

@pytest.mark.parametrize("filename,expected_valid", [
    ("valid_table.md", True),
    ("invalid_table.md", False),
])
def test_is_valid_gfm_table_fixtures(filename, expected_valid):
    path = os.path.join(FIXTURES_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    assert is_valid_gfm_table(content) == expected_valid


# ---- FORMAT_INSTRUCTIONS and REPAIR_INSTRUCTIONS checks ------------------

def test_format_instructions_diagram_mentions_types():
    diag_instr = FORMAT_INSTRUCTIONS["diagram"]
    assert "flowchart" in diag_instr.lower()
    assert "sequencediagram" in diag_instr.lower()
    assert "```mermaid" in diag_instr


def test_format_instructions_table_mentions_separator():
    table_instr = FORMAT_INSTRUCTIONS["table"]
    assert "---" in table_instr
    assert "|" in table_instr


def test_repair_instructions_diagram_mentions_constraints():
    diag_repair = REPAIR_INSTRUCTIONS["diagram"]
    assert "flowchart" in diag_repair.lower()
    assert "@{" in diag_repair


def test_repair_instructions_table_mentions_format():
    table_repair = REPAIR_INSTRUCTIONS["table"]
    assert "|" in table_repair
    assert "---" in table_repair


# ---- Retry path: bad then good -------------------------------------------

def test_run_structured_turn_retries_on_bad_mermaid(monkeypatch):
    from core.routers.chat import run_structured_turn
    
    call_count = 0
    
    async def fake_chat_bad_then_good(messages, temperature=0.2, json_mode=False):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return """Here is a bad diagram:
```mermaid
flowchart LR
    A["Unbalanced
```"""
        else:
            return """Here is the corrected diagram:
```mermaid
flowchart LR
    A["Node A"] --> B["Node B"]
```"""
    
    import core.routers.chat as chat_module
    monkeypatch.setattr(chat_module, "chat", fake_chat_bad_then_good)
    monkeypatch.setattr("core.rag.build_chat_messages", lambda eid, msg, hist, role=None: [{"role": "user", "content": msg}])
    
    async def run_test():
        return await run_structured_turn("test-eng", "draw a diagram", [], "diagram")
    
    result = asyncio.run(run_test())
    
    assert call_count == 2
    assert "flowchart LR" in result
    assert reply_has_valid_diagram(result) is True


def test_run_structured_turn_both_attempts_bad(monkeypatch):
    from core.routers.chat import run_structured_turn
    
    call_count = 0
    
    async def fake_chat_always_bad(messages, temperature=0.2, json_mode=False):
        nonlocal call_count
        call_count += 1
        return """Bad diagram both times:
```mermaid
flowchart LR
    A["Unbalanced
```"""
    
    import core.routers.chat as chat_module
    monkeypatch.setattr(chat_module, "chat", fake_chat_always_bad)
    monkeypatch.setattr("core.rag.build_chat_messages", lambda eid, msg, hist, role=None: [{"role": "user", "content": msg}])
    
    async def run_test():
        return await run_structured_turn("test-eng", "draw a diagram", [], "diagram")
    
    result = asyncio.run(run_test())
    
    assert call_count == 2
    assert "flowchart LR" in result
    assert reply_has_valid_diagram(result) is False


# ---- Orchestrator wiring -------------------------------------------------

def test_orchestrator_structured_intent_wiring(monkeypatch):
    from server.orchestration import Orchestrator
    
    canned_reply = """```mermaid
flowchart LR
    A["Test"] --> B["Diagram"]
```"""
    
    async def fake_run_structured_turn(engagement_id, message, history, intent, role=None):
        return canned_reply
    
    monkeypatch.setattr("server.orchestration.run_structured_turn", fake_run_structured_turn)
    monkeypatch.setattr("server.orchestration.store.get_active_engagement", lambda uid: {
        "id": "test-eng", "client_name": "Test", "name": "Test", "status": "active"
    })
    monkeypatch.setattr("server.orchestration.vectorstore.list_engagement_files", lambda eid: [])
    
    orch = Orchestrator()
    result = orch.chat_turn("draw a network diagram", history=[])
    
    assert result["kind"] == "chat"
    assert canned_reply in result["text"]


def test_orchestrator_report_intent_takes_priority(monkeypatch):
    from server.orchestration import Orchestrator
    
    def fake_generate_report_download(self, engagement_id, fmt, focus_text):
        return {
            "download_url": "/report/download/test.docx",
            "findings_count": 1,
            "overall_risk_rating": "Medium",
            "engagement": {"client_name": "Test", "engagement_name": "Test"},
        }
    
    monkeypatch.setattr(Orchestrator, "generate_report_download", fake_generate_report_download)
    monkeypatch.setattr("server.orchestration.store.get_active_engagement", lambda uid: {
        "id": "test-eng", "client_name": "Test", "name": "Test", "status": "active"
    })
    monkeypatch.setattr("server.orchestration.vectorstore.list_engagement_files", lambda eid: [])
    
    orch = Orchestrator()
    result = orch.chat_turn("generate a pdf report", history=[])
    
    assert result["kind"] == "report"


def test_orchestrator_plain_message_takes_normal_chat(monkeypatch):
    from server.orchestration import Orchestrator
    
    async def fake_chat(messages):
        return "Normal chat response"
    
    monkeypatch.setattr("engine.chat", fake_chat)
    monkeypatch.setattr("server.orchestration.store.get_active_engagement", lambda uid: {
        "id": "test-eng", "client_name": "Test", "name": "Test", "status": "active"
    })
    monkeypatch.setattr("server.orchestration.vectorstore.list_engagement_files", lambda eid: [])
    monkeypatch.setattr("server.orchestration.rag.build_chat_messages", lambda eid, msg, hist, role=None, retrieval_query=None: [{"role": "user", "content": msg}])
    
    orch = Orchestrator()
    result = orch.chat_turn("what is XSS?", history=[])
    
    assert result["kind"] == "chat"
    assert "Normal chat response" in result["text"]


def test_orchestrator_answers_question_sent_with_report_request(monkeypatch):
    from server.orchestration import Orchestrator

    asked, focus = [], []
    monkeypatch.setattr(Orchestrator, "_chat", lambda self, eid, msg, hist, role=None: asked.append(msg) or "Answer text")
    monkeypatch.setattr(Orchestrator, "generate_report", lambda self, eid, fmt, text="": focus.append((fmt, text)) or "Report summary")
    monkeypatch.setattr("server.orchestration._is_stub_backend", lambda: False)
    monkeypatch.setattr("server.orchestration.store.get_active_engagement", lambda uid: {
        "id": "test-eng", "client_name": "Test", "name": "Test", "status": "active"
    })

    result = Orchestrator().chat_turn("Is Telnet enabled on the firewall? Then generate a pdf report.", history=[])

    assert result["kind"] == "report"
    assert asked == ["Is Telnet enabled on the firewall?"]
    assert focus == [("pdf", "generate a pdf report.")]
    assert result["text"].index("Answer text") < result["text"].index("Report summary")


# from lab5-q02 in the reply-floor eval: mermaid rejects each ("would create a cycle", parse error)
_CLASH = 'flowchart TD\n    subgraph Internet["Internet Zone"]\n        Internet["Internet"]\n    end\n    Internet --> FW["Firewall"]'
_LABEL = 'flowchart TD\n    Attacker["Attacker"] -->|PERMIT_ALL (Unfiltered)| FW["Firewall"]'


def test_mermaid_that_mermaid_rejects_is_invalid():
    assert not is_valid_mermaid(_CLASH)
    assert not is_valid_mermaid(_LABEL)


def test_subgraph_label_text_is_not_a_node_id():
    code = 'flowchart TD\n    subgraph LAN["Internal LAN (10.0.0.0/24)"]\n        Admin["Admin"]\n    end\n    FW["FW"] --> LAN'
    assert is_valid_mermaid(code)


def test_repair_renames_the_subgraph_and_quotes_the_label():
    from core.structured import repair_mermaid
    fixed = repair_mermaid(_CLASH)
    assert "subgraph Internet_zone[" in fixed and 'Internet["Internet"]' in fixed and "Internet --> FW" in fixed
    assert is_valid_mermaid(fixed)
    assert '-->|"PERMIT_ALL (Unfiltered)"|' in repair_mermaid(_LABEL)
    assert repair_mermaid('flowchart LR\n    A["a"] -->|ok| B["b"]') == 'flowchart LR\n    A["a"] -->|ok| B["b"]'


def test_run_structured_turn_repairs_without_a_second_call(monkeypatch):
    from core.routers.chat import run_structured_turn
    import core.routers.chat as chat_module
    calls = []

    async def fake_chat(messages, temperature=0.2, json_mode=False):
        calls.append(1)
        return "Diagram:\n```mermaid\n" + _CLASH + "\n```"

    monkeypatch.setattr(chat_module, "chat", fake_chat)
    monkeypatch.setattr("core.rag.build_chat_messages", lambda eid, msg, hist, role=None: [{"role": "user", "content": msg}])
    result = asyncio.run(run_structured_turn("test-eng", "draw a diagram", [], "diagram"))
    assert len(calls) == 1 and reply_has_valid_diagram(result)


def test_report_prompts_use_the_severity_scale_and_chat_does_not():
    from core import analysis, rag
    from core.severity import SEVERITY_RUBRIC
    for prompt in (analysis.FLAT_SYSTEM_PROMPT, analysis.MAP_SYSTEM_PROMPT, analysis.REDUCE_SYSTEM_PROMPT):
        assert SEVERITY_RUBRIC in prompt
    assert "Severity scale" not in rag.SYSTEM_PERSONA  # it skewed an OWASP question towards the firewall file


def test_malformed_finding_is_dropped_not_the_report():
    from core.analysis import _drop_malformed_findings
    from core.reports.schema import SecurityReport
    good = {"title": "Open ACL", "severity": "Critical", "description": "d", "evidence": "permit ip any any", "remediation": "r"}
    data = {"title": "t", "client_context": "c", "scope": "s", "executive_summary": "e",
            "findings": [good, {"title": "System Architecture", "description": "flowchart TD"}],
            "overall_risk_rating": "Critical", "recommendations_summary": [], "diagram": None}
    report = SecurityReport.model_validate(_drop_malformed_findings(data))
    assert [f.title for f in report.findings] == ["Open ACL"]
