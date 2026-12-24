import pymupdf

from core.reports.pdf_report import render_pdf
from core.reports.schema import SecurityReport

SCRIPT = "<script>alert('x')</script>"
STRAY = "permit tcp any any eq 23 & log <b"


def _report():
    return SecurityReport.model_validate({
        "title": f"Review {SCRIPT}",
        "client_context": "Client <Acme & Co>",
        "scope": STRAY,
        "executive_summary": f"Summary {SCRIPT}",
        "findings": [{
            "title": "Telnet <enabled>",
            "severity": "High",
            "description": STRAY,
            "evidence": "line 1: <acl permit any any>\nline 2: snmp_community: public",
            "source_file": "fw<1>.txt",
            "framework": "NIST_800-53",
            "control_id": "AC-3 <x>",
            "remediation": f"Disable telnet {SCRIPT}",
        }],
        "overall_risk_rating": "High",
        "recommendations_summary": [STRAY, SCRIPT],
    })


def _pdf_text(path):
    with pymupdf.open(path) as doc:
        return " ".join(page.get_text() for page in doc)


def test_pdf_renders_markup_like_model_text_literally(tmp_path):
    out = render_pdf(_report(), str(tmp_path / "report.pdf"))
    text = _pdf_text(out)

    assert SCRIPT in text
    assert STRAY in text
    assert "<acl permit any any>" in text
    assert "snmp_community: public" in text
    assert "Client <Acme & Co>" in text
    assert "AC-3 <x>" in text


def test_findings_table_fits_page_and_wraps(tmp_path):
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.units import inch
    import core.reports.pdf_report as pdf

    widths = []
    real_table = pdf.Table

    def spy(data, colWidths=None, **kw):
        widths.append(sum(colWidths))
        return real_table(data, colWidths=colWidths, **kw)

    import pytest
    mp = pytest.MonkeyPatch()
    mp.setattr(pdf, "Table", spy)
    try:
        report = _report()
        report.findings[0].control_id = "CIS-12 " + "very long control text " * 5
        out = render_pdf(report, str(tmp_path / "wide.pdf"))
    finally:
        mp.undo()

    assert widths and widths[0] <= LETTER[0] - 2 * inch
    assert "fw<1>.txt" in _pdf_text(out)


def test_pdf_has_no_literal_backslash_n_from_double_escaped_evidence(tmp_path):
    report = _report().model_dump()
    report["findings"][0]["evidence"] = "encryption des\\nhash md5\\nip ssh version 1"
    out = render_pdf(SecurityReport.model_validate(report), str(tmp_path / "report.pdf"))
    text = _pdf_text(out)
    assert "\\n" not in text
    assert "encryption des" in text and "ip ssh version 1" in text
