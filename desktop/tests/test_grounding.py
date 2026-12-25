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
        assert len([h for h in index if h["metadata"]["framework"] == fw]) == len(grounding.listed_controls(fw))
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
    cost = {fw: sum(count_tokens(grounding.format_index_entry(h)) for h in grounding.listed_controls(fw))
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


def test_owasp_cwe_table_covers_each_category_once():
    cats = grounding.owasp_categories()
    assert set(cats) == grounding.known_ids()["OWASP_TOP10"]
    cwes = [c for entry in cats.values() for c in entry["cwes"]]
    assert len(cwes) == len(set(cwes))
    assert grounding.owasp_category_for_cwe("CWE-918") == "A01:2025"
    assert grounding.owasp_category_for_cwe("CWE-502") == "A08:2025"
    assert grounding.owasp_category_for_cwe("CWE-787") is None


def test_owasp_index_entries_say_what_they_cover():
    owasp = vectorstore.list_framework_controls("OWASP_TOP10")[0]
    assert "SSRF" in grounding.format_index_entry(owasp)
    assert "covers" not in grounding.format_control(owasp)
    cis = vectorstore.list_framework_controls("CIS_CONTROLS")[0]
    assert "covers" not in grounding.format_index_entry(cis)


def test_owasp_fit_follows_the_weakness_the_title_names():
    assert grounding.owasp_fit("Server-Side Request Forgery (SSRF)", "A05:2025") == "A01:2025"
    assert grounding.owasp_fit("Path Traversal Vulnerability", "A05:2025") == "A01:2025"
    assert grounding.owasp_fit("Insecure Deserialization via pickle.loads", "A05:2025") == "A08:2025"
    assert grounding.owasp_fit("Hardcoded Database Credentials", "A02:2025") == "A07:2025"
    assert grounding.owasp_fit("Use of CWE-918 in fetch_url", "A09:2025") == "A01:2025"


def test_owasp_fit_leaves_defensible_or_unclear_mappings():
    assert grounding.owasp_fit("SQL Injection in login", "A05:2025") is None
    assert grounding.owasp_fit("Hard-coded Credentials in Configuration", "A02:2025") is None  # CWE-260 is A02
    assert grounding.owasp_fit("Debug Mode and SQL Injection", "A07:2025") is None  # two categories named
    assert grounding.owasp_fit("Excessive IAM Permissions (Wildcard Principal)", "A01:2025") is None
    assert grounding.owasp_fit("Predictable Session Tokens", "A07:2025") is None


def test_valid_but_wrong_owasp_id_is_moved():
    findings = [_finding("OWASP_TOP10", "A09:2025", title="Server-Side Request Forgery (SSRF)"),
                _finding("NIST_800-53", "AC-3", title="Server-Side Request Forgery (SSRF)")]
    changes = grounding.ground_findings(findings)
    assert changes == [{"title": "Server-Side Request Forgery (SSRF)", "framework": "OWASP_TOP10",
                        "from": "A09:2025", "to": "A01:2025", "reason": "OWASP 2025 maps the named weakness here"}]
    assert findings[0].control_id == "A01:2025" and findings[1].control_id == "AC-3"


def test_cis_safeguards_are_cis_controls_but_not_listed():
    ids = grounding.known_ids()
    assert "CIS_BENCHMARKS" not in ids
    assert {"CIS-13", "5.2"} <= ids["CIS_CONTROLS"]
    listed = [h["metadata"]["control_id"] for h in grounding.listed_controls("CIS_CONTROLS")]
    assert listed == [f"CIS-{n}" for n in range(1, 19)]


def test_changed_seed_replaces_built_in_and_retired_framework_is_removed():
    vectorstore.seed_framework_chunks("TEST_FW", [{"id": "T-1", "text": "one"}])
    vectorstore.seed_framework_chunks("TEST_FW", [{"id": "T-1", "text": "one"}, {"id": "T-2", "text": "two"}])
    assert len(vectorstore.list_framework_controls("TEST_FW")) == 2
    vectorstore.load_verbatim_framework_document("TEST_VERBATIM", "doc.pdf", ["official text"])
    vectorstore.seed_framework_chunks("TEST_VERBATIM", [{"id": "V-1", "text": "seed"}])
    assert vectorstore.list_framework_controls("TEST_VERBATIM")[0]["text"] == "official text"
    seed_all_frameworks()
    assert vectorstore.list_framework_controls("TEST_FW") == []
    assert len(vectorstore.list_framework_controls("TEST_VERBATIM")) == 1


def test_common_cwes_follow_the_owasp_mapping():
    common = vectorstore.list_framework_controls("CWE_COMMON")
    top25 = grounding.known_ids()["CWE_TOP25"]
    assert len(common) == 29
    for hit in common:
        cid = hit["metadata"]["control_id"]
        assert cid not in top25
        assert grounding.owasp_category_for_cwe(cid) in hit["text"]


def test_code_role_index_lists_the_common_cwes(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    vectorstore.add_user_document_chunks("eng-code-index", "app.py", ["password = md5(pw).hexdigest()"])
    code = rag.build_context_block("eng-code-index", "What vulnerabilities are in this application?", role="code")
    general = rag.build_context_block("eng-code-index", "What vulnerabilities are in this application?", role="general")
    assert "[CWE_COMMON CWE-916] Use of Password Hash With Insufficient Computational Effort" in code
    assert "[CWE_COMMON CWE-916]" not in general.split(grounding.INDEX_HEADER)[-1]


def test_cti_role_index_lists_attack_techniques(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    vectorstore.add_user_document_chunks("eng-cti-index", "firewall.txt", ["permit tcp any any eq 3389"])
    q = "Which MITRE ATT&CK techniques could an attacker use against this environment?"
    cti = rag.build_context_block("eng-cti-index", q, role="cti")
    general = rag.build_context_block("eng-cti-index", q, role="general")
    assert "[MITRE_ATTACK T1133]" in cti and "[MITRE_ATTACK T1486]" in cti
    assert "[MITRE_ATTACK T1486]" not in general.split(grounding.INDEX_HEADER)[-1]


def test_common_cwes_are_not_searched_unless_asked_for():
    hits = vectorstore.query_frameworks_hybrid("Use of Password Hash With Insufficient Computational Effort", 20)
    hits += vectorstore.query_frameworks("Use of Password Hash With Insufficient Computational Effort", 20)
    assert hits and all(h["metadata"]["framework"] != "CWE_COMMON" for h in hits)
    own = vectorstore.query_frameworks_hybrid("password hash", 3, framework="CWE_COMMON")
    assert own and all(h["metadata"]["framework"] == "CWE_COMMON" for h in own)


def test_owasp_api_top10_is_named_apart_from_the_web_top10():
    assert grounding.named_frameworks("Map these to the OWASP API Security Top 10.") == ["OWASP_API_TOP10"]
    assert grounding.named_frameworks("What are the OWASP Top 10 risks?") == ["OWASP_TOP10"]
    ids = [h["metadata"]["control_id"] for h in grounding.listed_controls("OWASP_API_TOP10")]
    assert sorted(ids) == sorted(f"API{n}:2023" for n in range(1, 11))


def test_api_documents_get_the_api_top10_index(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    vectorstore.add_user_document_chunks("eng-api-index", "spec.yaml", ["openapi: 3.0.3\npaths:\n  /accounts/{id}:\n    get: {}"])
    vectorstore.add_user_document_chunks("eng-fw-index", "fw.txt", ["permit tcp any any eq 3389"])
    q = "What are the security issues in this document?"
    api = rag.build_context_block("eng-api-index", q, role="general")
    other = rag.build_context_block("eng-fw-index", q, role="general")
    assert "[OWASP_API_TOP10 API1:2023] Broken Object Level Authorization" in api
    assert "[OWASP_API_TOP10 API1:2023]" not in other


def test_code_role_keeps_the_cwe_lists_ahead_of_the_api_index(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    vectorstore.add_user_document_chunks("eng-api-code", "app.py", ["@app.route('/api/users')\ndef users(): return md5(pw)"])
    ctx = rag.build_context_block("eng-api-code", "What vulnerabilities are in this application?", role="code")
    index = ctx.split(grounding.INDEX_HEADER)[-1]
    assert "[CWE_COMMON CWE-916]" in index
    if "[OWASP_API_TOP10 API1:2023]" in index:
        assert index.index("[CWE_COMMON CWE-916]") < index.index("[OWASP_API_TOP10 API1:2023]")


def test_cti_index_fits_attack_techniques_when_documents_fill_the_prompt(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    lines = [f'203.0.113.45 "POST /v2/auth/login HTTP/1.1" 401 user="user{i}@mail.example"' for i in range(400)]
    chunks = ["\n".join(lines[i:i + 40]) for i in range(0, 400, 40)]
    vectorstore.add_user_document_chunks("eng-cti-big", "access.log", chunks)
    ctx = rag.build_context_block("eng-cti-big", "Which MITRE ATT&CK techniques do these logs show?", role="cti")
    index = ctx.split(grounding.INDEX_HEADER)[-1]
    assert "[MITRE_ATTACK T1110] Brute Force" in index and "[MITRE_ATTACK T1657] Financial Theft" in index
    assert "[MITRE_ATTACK TA0006]" not in index  # tactics come from retrieval, not the index
