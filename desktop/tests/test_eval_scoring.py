from eval import scoring

# Shape of core.rag.build_context_block() output, from the manual Q01 run.
CONTEXT = """=== Retrieved excerpts from uploaded documents ===

[firewall-config.txt — chunk 0]
hostname: fw-prod-01

[firewall-config.txt — chunk 1]
line vty 0 4

=== Relevant framework controls ===

[CWE_TOP25 CWE-79 (CWE Top 25 Most Dangerous Software Weaknesses 2023)] CWE-79: Improper Neutralization

[CIS_CONTROLS CIS-9 (CIS Controls v8.1 (paraphrased))] Improve protections for email and web browsers

[NIST_800-53 SI-10 (NIST SP 800-53 Rev.5)] Check the validity of information inputs

[NIST_800-53 AU-2 (NIST SP 800-53 Rev.5)] Develop and maintain event logging"""

# Fragment of the Llama-3.1-8B Q01 answer.
LLAMA_Q01 = (
    "A1:2017 - Injection: This risk is closely related to CWE-79 and CIS-5.2. "
    "A2:2017 - Broken Authentication: related to NIST_800-53 SI-10. "
    "A3:2017 - Sensitive Data Exposure: related to GDPR Art.35 (DPIA)."
)


def test_parse_retrieved_splits_documents_and_frameworks():
    parsed = scoring.parse_retrieved(CONTEXT)
    assert parsed["doc_chunks"] == [("firewall-config.txt", 0), ("firewall-config.txt", 1)]
    assert parsed["framework_hits"] == [
        ("CWE_TOP25", "CWE-79"), ("CIS_CONTROLS", "CIS-9"), ("NIST_800-53", "SI-10"), ("NIST_800-53", "AU-2"),
    ]


def test_precision_at_k_for_owasp_question_is_zero():
    hits = scoring.parse_retrieved(CONTEXT)["framework_hits"]
    assert scoring.precision_at_k(hits, ["OWASP_TOP10"]) == 0.0
    assert scoring.precision_at_k(hits, ["NIST_800-53"]) == 0.5
    assert scoring.precision_at_k(hits, None) is None


def test_extract_citations_normalises_ids():
    assert scoring.extract_citations(LLAMA_Q01) == [
        "A01:2017", "CWE-79", "CIS-5.2", "A02:2017", "SI-10", "A03:2017", "Art.35",
    ]


def test_citation_report_flags_citations_missing_from_context():
    report = scoring.citation_report(LLAMA_Q01, CONTEXT, scoring.load_corpus_ids())
    by_id = {c["id"]: c for c in report["citations"]}
    assert by_id["CWE-79"]["in_context"] and by_id["SI-10"]["in_context"]
    assert not by_id["CIS-5.2"]["in_context"] and not by_id["Art.35"]["in_context"]
    assert "CIS-5.2" in report["not_in_corpus"] and "A01:2017" in report["not_in_corpus"]
    assert "Art.35" not in report["not_in_corpus"]  # GDPR Art.35 is in the corpus, just not retrieved
    assert report["in_context_rate"] == 2 / 7


def test_issue_recall_matches_any_pattern():
    issues = [
        {"id": "acl", "any": ["permit ip any any", "PERMIT_ALL"]},
        {"id": "snmp", "any": ["community.{0,20}public"]},
        {"id": "nat", "severity": "low", "any": ["NAT_ACL"]},
    ]
    result = scoring.issue_recall("The PERMIT_ALL ACL is applied inbound.", issues)
    assert result["found"] == ["acl"] and result["missed"] == ["snmp", "nat"]
    assert result["recall"] == 1 / 3 and result["recall_core"] == 0.5
    assert scoring.issue_recall("anything", [])["recall"] is None


def test_looks_truncated():
    # Real ending of the Qwen3.5 4B Q01 reply (Issue 20).
    assert scoring.looks_truncated("| **Cryptographic Failures** | Critical | OWASP Top 10 (A02) | Enforce TLS 1.")
    assert scoring.looks_truncated("Remediation:\n```mermaid\ngraph TD")
    assert scoring.looks_truncated("Disable unencrypted services and")
    assert not scoring.looks_truncated("Disable unencrypted services.")
    assert not scoring.looks_truncated("| A | B |\n|---|---|\n| 1 | 2 |")


def test_engine_notes_count_as_truncated():
    from engine.llama_engine import CUT_OFF_NOTE, LOOP_NOTE
    assert scoring.looks_truncated("Enforce TLS 1." + CUT_OFF_NOTE)
    assert scoring.looks_truncated("Start. :2023:2023" + LOOP_NOTE)


def test_mapping_validity_checks_existence_not_fit():
    findings = [
        {"title": "Weak crypto", "framework": "MITRE_ATTACK", "control_id": "T1203"},
        {"title": "Unencrypted services", "framework": "OWASP_TOP10", "control_id": "A06:2025"},
        {"title": "Invented", "framework": "CIS_CONTROLS", "control_id": "CIS-5.2"},
        {"title": "Unmapped", "framework": None, "control_id": None},
    ]
    result = scoring.mapping_validity(findings, scoring.load_corpus_ids())
    assert [m["valid"] for m in result["mappings"]] == [True, True, False, False]
    assert result["valid_rate"] == 0.5


def test_dataset_issue_sets_are_valid_regex():
    import json
    import os
    import re

    path = os.path.join(os.path.dirname(scoring.__file__), "datasets", "lab_v1.json")
    with open(path, encoding="utf-8") as f:
        dataset = json.load(f)
    patterns = [p for issues in dataset["issue_sets"].values() for i in issues for p in i["any"]]
    patterns += [p for c in dataset["cases"] for i in c.get("expected_issues") or [] for p in i["any"]]
    for p in patterns:
        re.compile(p)
    for case in dataset["cases"]:
        assert case["fixture"] in dataset["fixtures"]
        for name in case.get("expected_issue_sets") or []:
            assert name in dataset["issue_sets"]


def test_strict_patterns_reject_passing_mentions():
    import json
    import os

    path = os.path.join(os.path.dirname(scoring.__file__), "datasets", "lab_v1.json")
    with open(path, encoding="utf-8") as f:
        sets = json.load(f)["issue_sets"]
    issues = {i["id"]: i for group in sets.values() for i in group}
    cases = {
        "fw-ospf-no-auth": ("The router runs OSPF area 0.", "OSPF has no authentication configured."),
        "iam-deny-mfa": ("Enable MFA for all users.", "DenyMFASetup blocks users from enrolling MFA devices."),
        "iam-s3-any-account": ("S3 buckets should be encrypted.", "Any AWS account can read and delete objects."),
        "iam-kms": ("Use KMS for encryption.", "Anyone can call kms:Decrypt."),
        "iam-cloudtrail": ("Enable CloudTrail in all regions.", "Anyone can stop CloudTrail logging."),
        "app-md5-passwords": ("The session token uses MD5.", "Passwords are hashed with MD5."),
        "app-yaml-load": ("Config is stored as YAML.", "yaml.load on request data allows code execution."),
        "fw-ssh-v1": ("SSH is enabled.", "SSH protocol version 1 is obsolete."),
        "fw-permit-any-any": ("ACLs exist.", "The WAN ACL allows any to any."),
        "iam-full-admin": ("Review admin roles.", "It grants all actions on all resources."),
    }
    for issue_id, (lazy, good) in cases.items():
        result = scoring.issue_recall(lazy, [issues[issue_id]])
        assert result["recall"] == 0, (issue_id, lazy)
        assert scoring.issue_recall(good, [issues[issue_id]])["recall"] == 1, (issue_id, good)


def test_mapping_fit_checks_the_expected_owasp_category():
    issues = [{"id": "ssrf", "any": ["SSRF"], "owasp": ["A01:2025"]},
              {"id": "sqli", "any": ["SQL injection"], "owasp": ["A05:2025"]}]
    findings = [
        {"title": "Server-Side Request Forgery (SSRF)", "framework": "OWASP_TOP10", "control_id": "A05:2025"},
        {"title": "Unsafe query", "description": "SQL injection in login", "framework": "OWASP_TOP10", "control_id": "A05:2025"},
        {"title": "SSRF", "framework": "NIST_800-53", "control_id": "SC-7"},
        {"title": "Telnet enabled", "framework": "OWASP_TOP10", "control_id": "A02:2025"},
    ]
    result = scoring.mapping_fit(findings, issues)
    assert [(m["issue"], m["fits"]) for m in result["mappings"]] == [("ssrf", False), ("sqli", True)]
    assert result["fit_rate"] == 0.5


def test_cwe_owasp_pairs_follow_the_official_mapping():
    text = ("### SSRF\n* CWE ID: CWE-918\n* Impact: internal calls.\n* Controls: OWASP_TOP10 A05:2025\n\n"
            "### Credentials\n* Controls:\n  * A02:2025\n  * A07:2025\n  * CWE-798\n\n"
            "### Overflow\n* CWE-787\n* Controls: A06:2025\n\n"
            "| Hard-coded credentials | A07:2025, CWE-798 |\n| Audit logs | A09:2025 |")
    result = scoring.cwe_owasp_pairs(text)
    assert [(p["cwe"], p["consistent"]) for p in result["pairs"]] == [
        ("CWE-918", False), ("CWE-798", True), ("CWE-798", True)]
    assert result["consistent_rate"] == 2 / 3


def test_dataset_owasp_categories_exist():
    import json
    import os

    path = os.path.join(os.path.dirname(scoring.__file__), "datasets", "lab_v1.json")
    with open(path, encoding="utf-8") as f:
        sets = json.load(f)["issue_sets"]
    owasp = scoring.load_corpus_ids()["OWASP_TOP10"]
    expected = [c for group in sets.values() for i in group for c in i.get("owasp", [])]
    assert expected and set(expected) <= owasp
