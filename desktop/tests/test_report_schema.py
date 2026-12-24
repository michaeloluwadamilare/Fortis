from typing import get_args

import pytest

from core.frameworks import FRAMEWORK_NAMES
from core.reports.schema import Finding, FrameworkName, SecurityReport, normalize_framework


def _finding(**overrides):
    base = {
        "title": "Open management port",
        "severity": "High",
        "description": "SSH exposed to the internet.",
        "evidence": "allow tcp any any 22",
        "remediation": "Restrict SSH to a bastion host.",
    }
    base.update(overrides)
    return base


def test_schema_accepts_every_seeded_framework():
    assert set(get_args(FrameworkName)) == set(FRAMEWORK_NAMES)


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("CIS_BENCHMARKS CIS-8 (CIS Controls v8.1)", ("CIS_CONTROLS", "CIS-8")),
        ("CIS Benchmarks CIS-13", ("CIS_CONTROLS", "CIS-13")),
        ("OWASP_TOP10 A06:2025 (OWASP Top 10:2025)", ("OWASP_TOP10", "A06:2025")),
        ("NIST_800-53 AC-3 (NIST SP 800-53 Rev.5)", ("NIST_800-53", "AC-3")),
        ("[NIST_CSF PR.AC-1]", ("NIST_CSF", "PR.AC-1")),
        ("OWASP Top 10", ("OWASP_TOP10", None)),
        ("nist_csf", ("NIST_CSF", None)),
        ("SOC 2 CC6.1", ("SOC_2", "CC6.1")),
        ("Made Up Framework X-1", (None, None)),
        ("null", (None, None)),
        ("", (None, None)),
    ],
)
def test_normalize_framework(raw, expected):
    assert normalize_framework(raw) == expected


def test_finding_splits_control_id_from_framework():
    f = Finding.model_validate(_finding(framework="NIST_800-53 AC-3 (NIST SP 800-53 Rev.5)"))
    assert f.framework == "NIST_800-53"
    assert f.control_id == "AC-3"


def test_finding_keeps_explicit_control_id():
    f = Finding.model_validate(_finding(framework="OWASP_TOP10 A06:2025", control_id="A01:2025"))
    assert f.framework == "OWASP_TOP10"
    assert f.control_id == "A01:2025"


def test_unknown_framework_does_not_reject_report():
    report = SecurityReport.model_validate({
        "title": "Firewall review",
        "client_context": "c",
        "scope": "s",
        "executive_summary": "e",
        "findings": [
            _finding(framework="CIS_BENCHMARKS CIS-8 (CIS Controls v8.1)"),
            _finding(framework="Made Up Framework", control_id="X-1"),
        ],
        "overall_risk_rating": "High",
        "recommendations_summary": ["r"],
    })
    assert report.findings[0].framework == "CIS_CONTROLS"
    assert report.findings[1].framework is None
    assert report.findings[1].control_id is None


def test_control_id_notes_are_stripped_including_nested():
    f = Finding.model_validate(_finding(
        framework="CIS_BENCHMARKS 3.4 (CIS Controls v8.1)",
        control_id="CIS-12 (CIS Controls v8.1 (paraphrased))",
    ))
    assert f.framework == "CIS_CONTROLS"
    assert f.control_id == "CIS-12"


@pytest.mark.parametrize("framework", [None, "OWASP_TOP10"])
def test_control_id_notes_stripped_with_or_without_framework(framework):
    f = Finding.model_validate(_finding(framework=framework, control_id="A01:2025 (OWASP Top 10:2025)"))
    assert f.control_id == "A01:2025"


def test_control_id_that_is_only_a_note_becomes_none():
    f = Finding.model_validate(_finding(framework="NIST_800-53 AC-3", control_id="(paraphrased)"))
    assert f.control_id == "AC-3"


# Shapes from a real Qwen3.5 4B report: line breaks and quotes escaped twice.
@pytest.mark.parametrize("raw, expected", [
    ("line vty 0 4\\ntransport input telnet\\nlogin local", "line vty 0 4\ntransport input telnet\nlogin local"),
    ('result = subprocess.run(f\\"ping -c 1 {host}\\", shell=True)', 'result = subprocess.run(f"ping -c 1 {host}", shell=True)'),
    ("no logging host\nlogging buffered 512", "no logging host\nlogging buffered 512"),
    ('Principal: "*"', 'Principal: "*"'),
    ("C:\\Users\\admin\\fw.txt", "C:\\Users\\admin\\fw.txt"),
])
def test_double_escaped_evidence_is_unescaped_once(raw, expected):
    assert Finding.model_validate(_finding(evidence=raw)).evidence == expected


def test_double_escaped_description_and_remediation_are_unescaped():
    f = Finding.model_validate(_finding(description="a\\nb", remediation='use \\"ssh\\"'))
    assert f.description == "a\nb" and f.remediation == 'use "ssh"'
