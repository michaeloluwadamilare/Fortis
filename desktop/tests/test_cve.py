import pytest

from core import cve, rag, vectorstore
from core.frameworks import seed_all_frameworks
from eval import scoring

INVENTORY = """nginx/1.18.0 built with OpenSSL 1.1.1k
flask==2.2.2
werkzeug==2.2.2
requests==2.31.0
jinja2==3.1.4
"""


@pytest.fixture(autouse=True, scope="module")
def _frameworks():
    seed_all_frameworks()


def test_openssl_letter_versions_order_like_openssl():
    ranges = [{"versionStartIncluding": "1.1.1", "versionEndExcluding": "1.1.1l"}]
    assert cve.affected("1.1.1k", ranges)
    assert cve.affected("1.1.1", ranges)
    assert not cve.affected("1.1.1l", ranges)
    assert not cve.affected("1.1.0", ranges)
    assert cve.affected("1.0.2z", [{"versionEndExcluding": "1.0.2za"}])


def test_exact_and_short_versions_match():
    assert cve.affected("3.0.0", [{"version": "3.0.0"}])
    assert cve.affected("1.18", [{"versionStartIncluding": "0.6.18", "versionEndExcluding": "1.20.1"}])


def test_components_are_read_from_inventories_and_banners():
    found = cve.components(INVENTORY)
    assert found["nginx"] == "1.18.0" and found["openssl"] == "1.1.1k" and found["werkzeug"] == "2.2.2"
    assert cve.components("psycopg2-binary==2.9.9") == {}


def test_only_affected_versions_get_cves():
    ids = {c["id"] for c, _ in cve.known_cves([INVENTORY])}
    assert {"CVE-2021-23017", "CVE-2022-0778", "CVE-2023-30861", "CVE-2024-34069"} <= ids
    assert "CVE-2023-32681" not in ids  # requests 2.31.0 has the fix
    assert not any(c["package"] == "jinja2" for c, _ in cve.known_cves([INVENTORY]))


def test_cve_line_gives_the_fix_for_the_matched_branch():
    line = next(cve.format_cve(c, v) for c, v in cve.known_cves([INVENTORY]) if c["id"] == "CVE-2022-0778")
    assert line.startswith("[NVD CVE-2022-0778] openssl 1.1.1k is affected (fixed in 1.1.1n). CVSS 7.5 HIGH")
    assert "1.0.2zd" not in line


def test_summary_drops_the_project_preamble():
    text = "Werkzeug is a comprehensive WSGI web application library. The debugger can run code."
    assert cve.summary(text) == "The debugger can run code."


def test_chat_context_lists_cves_for_inventories_only(monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    vectorstore.add_user_document_chunks("eng-cve-inv", "inventory.txt", [INVENTORY])
    vectorstore.add_user_document_chunks("eng-cve-none", "fw.txt", ["permit tcp any any eq 3389"])
    q = "Which known CVEs affect these components?"
    ctx = rag.build_context_block("eng-cve-inv", q, role="general")
    assert cve.HEADER in ctx and "[NVD CVE-2021-23017] nginx 1.18.0" in ctx
    assert ctx.index(cve.HEADER) < ctx.index("=== Relevant framework controls ===")
    assert cve.HEADER not in rag.build_context_block("eng-cve-none", q, role="general")


def test_cve_report_splits_expected_from_invented():
    r = scoring.cve_report("Patch CVE-2021-23017 and cve-2022-0778; also CVE-2099-0001.",
                           ["CVE-2021-23017", "CVE-2022-0778", "CVE-2021-3711"])
    assert r["correct"] == ["CVE-2021-23017", "CVE-2022-0778"] and r["wrong"] == ["CVE-2099-0001"]
    assert r["recall"] == pytest.approx(2 / 3) and r["precision"] == pytest.approx(2 / 3)
