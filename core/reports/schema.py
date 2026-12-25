import json
import re
from typing import Any, Dict, List, Literal, Optional, get_args
from pydantic import BaseModel, Field, model_validator

SeverityLevel = Literal["Critical", "High", "Medium", "Low", "Informational"]
# Must match the corpus seeded by core/frameworks (FRAMEWORK_NAMES).
FrameworkName = Literal[
    "NIST_CSF", "OWASP_TOP10", "CIS_CONTROLS", "MITRE_ATTACK",
    "ISO_27001", "PCI_DSS", "SOC_2", "GDPR", "HIPAA", "NIST_800-53", "CWE_TOP25", "CWE_COMMON", "OWASP_API_TOP10",
]


def _key(text: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", text.upper())


_FRAMEWORKS_BY_KEY = {_key(name): name for name in get_args(FrameworkName)}
_FRAMEWORKS_BY_KEY["CISBENCHMARKS"] = "CIS_CONTROLS"  # the old seed labelled CIS Controls safeguards this way
for _alias in ("OWASPAPI", "OWASPAPISECURITY", "OWASPAPISECURITYTOP10", "OWASPAPITOP102023"):
    _FRAMEWORKS_BY_KEY[_alias] = "OWASP_API_TOP10"


def _strip_notes(text: str) -> str:
    """Drop bracketed notes such as "(CIS Controls v8.1 (paraphrased))"."""
    while True:
        stripped = re.sub(r"\([^()]*\)", "", text)
        if stripped == text:
            return " ".join(text.split()).strip(" []")
        text = stripped


def normalize_framework(raw: Any) -> tuple:
    """Split model output like "NIST_800-53 AC-3 (NIST SP 800-53 Rev.5)" into
    ("NIST_800-53", "AC-3"). Unknown frameworks become (None, None) so one bad
    mapping doesn't reject the whole report."""
    if not isinstance(raw, str):
        return None, None
    text = _strip_notes(raw)
    if not text or text.lower() == "null":
        return None, None
    tokens = text.split()
    for count in range(len(tokens), 0, -1):
        name = _FRAMEWORKS_BY_KEY.get(_key(" ".join(tokens[:count])))
        if name:
            control = " ".join(tokens[count:]) or None
            return name, control
    return None, None


_ESCAPED_RE = re.compile(r'\\[n"t]')


def _unescape_once(text: str) -> str:
    """Undo a second layer of JSON escaping ("a\\nb" written for a line break)."""
    if "\n" in text or not _ESCAPED_RE.search(text):
        return text
    try:
        return json.loads('"' + re.sub(r'(?<!\\)"', r'\"', text) + '"')
    except ValueError:  # e.g. a Windows path with \U, which is not an escape
        return text


class Finding(BaseModel):
    title: str
    severity: SeverityLevel
    description: str
    evidence: str = Field(description="Quoted or paraphrased evidence from the source document")
    source_file: Optional[str] = None
    framework: Optional[FrameworkName] = None
    control_id: Optional[str] = None
    remediation: str

    @model_validator(mode="before")
    @classmethod
    def _normalize_framework(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        data = dict(data)
        for field in ("title", "description", "evidence", "remediation"):
            if isinstance(data.get(field), str):
                data[field] = _unescape_once(data[field])
        if isinstance(data.get("control_id"), str):
            data["control_id"] = _strip_notes(data["control_id"]) or None
        if data.get("framework") is not None:
            name, control = normalize_framework(data["framework"])
            data["framework"] = name
            data["control_id"] = (data.get("control_id") or control) if name else None
        return data


class SecurityReport(BaseModel):
    title: str
    client_context: str = Field(description="One-paragraph summary of what was reviewed")
    scope: str
    executive_summary: str
    findings: List[Finding]
    overall_risk_rating: SeverityLevel
    recommendations_summary: List[str]
    diagram: Optional[str] = Field(default=None, description="Optional mermaid flowchart source describing the client architecture or data flow")

SEVERITY_ORDER = ["Critical", "High", "Medium", "Low", "Informational"]


def severity_counts(report: SecurityReport) -> Dict[str, int]:
    counts = {sev: 0 for sev in SEVERITY_ORDER}
    for finding in report.findings:
        if finding.severity in counts:
            counts[finding.severity] += 1
    return counts


def framework_counts(report: SecurityReport) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for finding in report.findings:
        if finding.framework:
            counts[finding.framework] = counts.get(finding.framework, 0) + 1
    return counts
