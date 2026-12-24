import pytest

from core import grounding, rag, vectorstore
from core.frameworks import seed_all_frameworks
from core.reports.schema import Finding
from core.token_utils import count_tokens
from eval import scoring


@pytest.fixture(autouse=True, scope="module")
def _frameworks():
    seed_all_frameworks()


def _hit(framework, control_id, text, **meta):
    return {"text": text, "metadata": {"framework": framework, "control_id": control_id, **meta}, "distance": None}


def _finding(framework, control_id, title="SQL injection in login form"):
    return Finding(
        title=title, severity="High", description="User input is concatenated into a SQL query.",
        evidence="query = 'SELECT * FROM users WHERE name=' + name", framework=framework,
        control_id=control_id, remediation="Use parameterised queries.",
    )


def test_named_frameworks_are_detected():
    assert grounding.named_frameworks("Map this to the OWASP Top 10") == ["OWASP_TOP10"]
    assert grounding.named_frameworks("Use NIST CSF and CIS Controls") == ["NIST_CSF", "CIS_CONTROLS"]
    assert grounding.named_frameworks("Is the firewall secure?") == []


def test_cwe_title_comes_from_the_text():
    hit = _hit("CWE_TOP25", "CWE-89", "CWE-89: Improper Neutralization of SQL Commands. Long detail here.",
               category="Injection")
    assert grounding.control_title(hit) == "Improper Neutralization of SQL Commands"


def test_named_framework_is_listed_in_full_with_current_ids():
    full, _ = grounding.select_controls("Which OWASP risks apply?", [], 2000)
    ids = [h["metadata"]["control_id"] for h in full if h["metadata"]["framework"] == "OWASP_TOP10"]
    assert ids == [f"A{n:02d}:2025" for n in range(1, 11)]


def test_index_lists_whole_frameworks_within_budget():
    full, index = grounding.select_controls("Is the firewall secure?", [], 700)
    lines = grounding.format_controls(full, index)
    assert sum(count_tokens(line) for line in lines) <= 700
    listed = {h["metadata"]["framework"] for h in index}
    for fw in listed:
        assert len([h for h in index if h["metadata"]["framework"] == fw]) == len(vectorstore.list_framework_controls(fw))
    assert "OWASP_TOP10" in listed and "NIST_800-53" not in listed


def test_retrieved_hit_is_not_repeated_in_the_index():
    hit = vectorstore.list_framework_controls("OWASP_TOP10")[4]
    full, index = grounding.select_controls("Is the firewall secure?", [hit], 2000)
    keys = [grounding._key(h) for h in full + index]
    assert keys.count(("OWASP_TOP10", "A05:2025")) == 1


def test_context_labels_stay_parseable():
    full, index = grounding.select_controls("Which OWASP risks apply?", [], 2000)
    block = "=== Relevant framework controls ===\n" + "\n".join(grounding.format_controls(full, index))
    hits = scoring.parse_retrieved(block)["framework_hits"]
    assert ("OWASP_TOP10", "A05:2025") in hits and ("CIS_CONTROLS", "CIS-1") in hits


def test_chat_prompt_forbids_ids_from_memory():
    assert "from your knowledge" not in rag.SYSTEM_PERSONA


def test_unknown_control_id_is_remapped_within_its_framework():
    findings = [_finding("OWASP_TOP10", "A03:2021"), _finding("NIST_800-53", "AC-3")]
    changes = grounding.ground_findings(findings)
    assert len(changes) == 1 and changes[0]["from"] == "A03:2021"
    assert findings[0].framework == "OWASP_TOP10"
    assert findings[0].control_id in grounding.known_ids()["OWASP_TOP10"]
    assert findings[1].control_id == "AC-3"


def test_findings_without_a_control_are_left_alone():
    findings = [_finding(None, None)]
    assert grounding.ground_findings(findings) == []
    assert findings[0].control_id is None


def test_apply_grounding_matches_the_raw_findings():
    raw = [{"title": "A", "framework": "OWASP_TOP10", "control_id": "A03:2021"},
           {"title": "B", "framework": "NIST_800-53", "control_id": "AU-99"}]
    changes = [{"title": "A", "framework": "OWASP_TOP10", "from": "A03:2021", "to": "A05:2025"},
               {"title": "B", "framework": "NIST_800-53", "from": "AU-99", "to": None}]
    out = scoring.apply_grounding(raw, changes)
    assert out[0]["control_id"] == "A05:2025"
    assert out[1]["framework"] is None and out[1]["control_id"] is None
    assert raw[0]["control_id"] == "A03:2021"


def test_empty_index_list_means_no_index():
    full, index = grounding.select_controls("Is the policy complete?", [], 2000, [])
    assert index == [] and full == []


def test_whole_document_question_gets_no_index(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    vectorstore.add_user_document_chunks("eng-policy-index", "policy.txt", ["1. Passwords rotate every 90 days."])
    context = rag.build_context_block("eng-policy-index", "What are the biggest gaps in this policy?")
    assert "Full text of uploaded documents" in context
    assert grounding.INDEX_HEADER not in context


def test_framework_too_big_for_the_budget_is_skipped_not_the_rest():
    cost = {fw: sum(count_tokens(grounding.format_index_entry(h)) for h in vectorstore.list_framework_controls(fw))
            for fw in grounding.INDEX_FRAMEWORKS}
    assert cost["NIST_800-53"] > cost["CWE_TOP25"]
    budget = count_tokens(grounding.INDEX_HEADER) + sum(cost.values()) - cost["NIST_800-53"]
    _, index = grounding.select_controls("Is the app secure?", [], budget)
    listed = {h["metadata"]["framework"] for h in index}
    assert "NIST_800-53" not in listed and "CWE_TOP25" in listed


def test_chat_controls_shrink_to_keep_room_for_the_reply(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "n_ctx", 8192)
    assert rag._chat_framework_budget([]) == rag._FRAMEWORK_BUDGET_TOKENS
    docs = [{"text": "x" * 4 * 1300}]
    budget = rag._chat_framework_budget(docs)
    assert budget < rag._FRAMEWORK_BUDGET_TOKENS
    assert (1300 + budget) * rag._CONTEXT_UNDERCOUNT + rag._SYSTEM_AND_QUESTION_TOKENS <= 8192 - rag._CHAT_REPLY_FLOOR
    assert rag._chat_framework_budget([{"text": "x" * 4 * 8000}]) == 400
