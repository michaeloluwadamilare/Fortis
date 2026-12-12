import re
from typing import Any, Dict, List, Literal, Optional, get_args
from pydantic import BaseModel, Field, model_validator

SeverityLevel = Literal["Critical", "High", "Medium", "Low", "Informational"]
# Must match the corpus seeded by core/frameworks (FRAMEWORK_NAMES).
FrameworkName = Literal[
    "NIST_CSF", "OWASP_TOP10", "CIS_CONTROLS", "MITRE_ATTACK", "CIS_BENCHMARKS",
    "ISO_27001", "PCI_DSS", "SOC_2", "GDPR", "HIPAA", "NIST_800-53", "CWE_TOP25",
]


def _key(text: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", text.upper())


_FRAMEWORKS_BY_KEY = {_key(name): name for name in get_args(FrameworkName)}


def normalize_framework(raw: Any) -> tuple:
    """Split model output like "NIST_800-53 AC-3 (NIST SP 800-53 Rev.5)" into
    ("NIST_800-53", "AC-3"). Unknown frameworks become (None, None) so one bad
    mapping doesn't reject the whole report."""
    if not isinstance(raw, str):
        return None, None
    text = re.sub(r"\(.*?\)", "", raw).strip(" []")
    if not text or text.lower() == "null":
        return None, None
    tokens = text.split()
    for count in range(len(tokens), 0, -1):
        name = _FRAMEWORKS_BY_KEY.get(_key(" ".join(tokens[:count])))
        if name:
            control = " ".join(tokens[count:]) or None
            return name, control
    return None, None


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
        if isinstance(data, dict) and data.get("framework") is not None:
            data = dict(data)
            name, control = normalize_framework(data["framework"])
            data["framework"] = name
            if name is None:
                data["control_id"] = None
            elif control and not data.get("control_id"):
                data["control_id"] = control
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
