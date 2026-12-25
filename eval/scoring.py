"""Automatic scoring for eval answers and reports. Pure functions, no model or server."""

import json
import os
import re
from typing import Dict, Iterable, List, Optional

_FRAMEWORK_DIR = os.path.join(os.path.dirname(__file__), "..", "core", "frameworks")

# Citation patterns, each normalised to the corpus ID format.
_CITATION_PATTERNS = [
    (re.compile(r"\bA(\d{1,2}):(20\d\d)\b"), lambda m: f"A{int(m.group(1)):02d}:{m.group(2)}"),
    (re.compile(r"\bCWE-\d+\b"), lambda m: m.group(0)),
    (re.compile(r"\bTA\d{4}\b"), lambda m: m.group(0)),
    (re.compile(r"\bT\d{4}(?:\.\d{3})?\b"), lambda m: m.group(0)),
    (re.compile(r"\b(?:AC|AT|AU|CA|CM|CP|IA|IR|MA|MP|PE|PL|PM|PS|PT|RA|SA|SC|SI|SR)-\d{1,2}\b"), lambda m: m.group(0)),
    (re.compile(r"\b(?:GV|ID|PR|DE|RS|RC)\.[A-Z]{2}\b"), lambda m: m.group(0)),
    (re.compile(r"\bCIS[- ](?:Control\s*)?(\d{1,2}(?:\.\d{1,2})?)\b"), lambda m: f"CIS-{m.group(1)}"),
    (re.compile(r"\bArt\.\s?(\d{1,3})\b"), lambda m: f"Art.{m.group(1)}"),
    (re.compile(r"\bA\.\d{1,2}\.\d{1,2}\b"), lambda m: m.group(0)),
    (re.compile(r"\bReq(?:uirement)?\s?(\d{1,2})\b"), lambda m: f"Req{m.group(1)}"),
    (re.compile(r"\bCC\d(?:\.\d)?\b"), lambda m: m.group(0)),
]

_DOC_CHUNK_RE = re.compile(r"^\[(.+?) — chunk (\d+)\]", re.M)
_FRAMEWORK_HIT_RE = re.compile(r"^\[([A-Z0-9_\-]+) (\S+?)(?: \(.*\))?\] ", re.M)


def load_corpus_ids(framework_dir: str = _FRAMEWORK_DIR) -> Dict[str, set]:
    """Framework name -> set of control IDs in the seeded corpus."""
    from core.frameworks import _FILES

    ids = {}
    for framework, filename in _FILES.items():
        with open(os.path.join(framework_dir, filename), encoding="utf-8") as f:
            ids[framework] = {str(c.get("id")) for c in json.load(f)}
    return ids


def parse_retrieved(context: str) -> Dict[str, list]:
    """Split a build_context_block() string into document chunks and framework hits."""
    return {
        "doc_chunks": [(m.group(1), int(m.group(2))) for m in _DOC_CHUNK_RE.finditer(context)],
        "framework_hits": [(m.group(1), m.group(2)) for m in _FRAMEWORK_HIT_RE.finditer(context)],
    }


def precision_at_k(framework_hits: List[tuple], expected_frameworks: Optional[Iterable[str]]) -> Optional[float]:
    """Share of retrieved framework hits from a framework the question names. None if not applicable."""
    if not expected_frameworks or not framework_hits:
        return None if not expected_frameworks else 0.0
    expected = set(expected_frameworks)
    return sum(1 for fw, _ in framework_hits if fw in expected) / len(framework_hits)


def extract_citations(text: str) -> List[str]:
    """Distinct control IDs cited in text, in order of first appearance."""
    found = []
    for pattern, normalise in _CITATION_PATTERNS:
        for m in pattern.finditer(text):
            found.append((m.start(), normalise(m)))
    seen, ordered = set(), []
    for _, cid in sorted(found):
        if cid not in seen:
            seen.add(cid)
            ordered.append(cid)
    return ordered


def citation_report(answer: str, context: Optional[str], corpus_ids: Dict[str, set]) -> Dict:
    """Classify each citation: present in the retrieved context, and present in the corpus at all."""
    all_ids = set().union(*corpus_ids.values()) if corpus_ids else set()
    context_ids = set(extract_citations(context)) if context else set()
    rows = []
    for cid in extract_citations(answer):
        rows.append({
            "id": cid,
            "in_context": cid in context_ids if context is not None else None,
            "in_corpus": cid in all_ids,
        })
    n = len(rows)
    grounded = sum(1 for r in rows if r["in_context"])
    return {
        "citations": rows,
        "count": n,
        "in_context_rate": (grounded / n) if n and context is not None else None,
        "not_in_corpus": [r["id"] for r in rows if not r["in_corpus"]],
    }


def issue_recall(text: str, expected_issues: List[Dict]) -> Dict:
    """Which expected issues the text mentions. Each issue matches if any of its regexes does."""
    found, missed = [], []
    for issue in expected_issues:
        hit = any(re.search(p, text, re.I | re.M) for p in issue["any"])
        (found if hit else missed).append(issue["id"])
    n = len(expected_issues)
    core = [i["id"] for i in expected_issues if i.get("severity") != "low"]
    core_found = [i for i in found if i in core]
    return {"found": found, "missed": missed, "recall": (len(found) / n) if n else None,
            "recall_core": (len(core_found) / len(core)) if core else None}


def looks_truncated(text: str) -> bool:
    """Heuristic: a reply that stops without closing punctuation, a table row or a code fence."""
    t = text.rstrip()
    if not t or re.search(r"\*Reply (cut off|stopped):", t[-120:]):
        return True  # empty, or the engine's own cut-off / loop note
    if t.count("```") % 2 == 1:
        return True
    last_line = t.splitlines()[-1].strip()
    if last_line.startswith("|") and not last_line.endswith("|"):
        return True  # stopped inside a table row
    return t[-1] not in ".!?)]}|*`\"'>:"


def mapping_validity(findings: List[Dict], corpus_ids: Dict[str, set]) -> Dict:
    """For report findings: is each (framework, control_id) pair a real entry in the corpus?
    Checks existence only, not whether the control fits the finding."""
    rows = []
    for f in findings:
        fw, cid = f.get("framework"), f.get("control_id")
        rows.append({
            "title": f.get("title"),
            "framework": fw,
            "control_id": cid,
            "valid": bool(fw and cid and cid in corpus_ids.get(fw, set())),
        })
    n = len(rows)
    return {"mappings": rows, "valid_rate": (sum(r["valid"] for r in rows) / n) if n else None}


def _owasp_cwe_table(framework_dir: str = _FRAMEWORK_DIR) -> Dict[str, str]:
    """CWE ID -> its OWASP 2025 category, from the official mapping."""
    with open(os.path.join(framework_dir, "owasp_top10_cwe.json"), encoding="utf-8") as f:
        categories = json.load(f)["categories"]
    return {cwe: cat for cat, c in categories.items() for cwe in c["cwes"]}


def _issue_for(finding: Dict, issues: List[Dict]) -> Optional[Dict]:
    """The expected issue a finding is about: matched on its title, else its description."""
    for field in ("title", "description"):
        text = str(finding.get(field) or "")
        for issue in issues:
            if any(re.search(p, text, re.I | re.M) for p in issue["any"]):
                return issue
    return None


def mapping_fit(findings: List[Dict], issues: List[Dict]) -> Dict:
    """For OWASP-mapped findings of an issue with an expected category: is the category the
    one OWASP 2025 gives that weakness? Unlike mapping_validity, this checks relevance."""
    rows = []
    for f in findings:
        if f.get("framework") != "OWASP_TOP10":
            continue
        issue = _issue_for(f, issues)
        if not issue or not issue.get("owasp"):
            continue
        rows.append({"title": f.get("title"), "issue": issue["id"], "control_id": f.get("control_id"),
                     "fits": f.get("control_id") in issue["owasp"]})
    n = len(rows)
    return {"mappings": rows, "fit_rate": (sum(r["fits"] for r in rows) / n) if n else None}


def severity_fit(findings: List[Dict], issues: List[Dict]) -> Dict:
    """For findings of an issue with a "rubric_severity": is the severity the one the report
    rubric (core/severity.py) gives that issue?"""
    rows = []
    for f in findings:
        issue = _issue_for(f, issues)
        if not issue or not issue.get("rubric_severity"):
            continue
        rows.append({"title": f.get("title"), "issue": issue["id"], "severity": f.get("severity"),
                     "expected": issue["rubric_severity"], "fits": f.get("severity") == issue["rubric_severity"]})
    n = len(rows)
    return {"ratings": rows, "fit_rate": (sum(r["fits"] for r in rows) / n) if n else None}


_OWASP_ID_RE = re.compile(r"\bA(\d{1,2}):2025\b")


def cwe_owasp_pairs(text: str, table: Optional[Dict[str, str]] = None) -> Dict:
    """For each block of an answer (split at blank lines, headings and table rows) that cites
    OWASP 2025 IDs and CWEs: is each CWE's OWASP category among the IDs the block cites?
    CWEs OWASP doesn't map are skipped."""
    table = table if table is not None else _owasp_cwe_table()
    rows = []
    for block in re.split(r"\n\s*\n|\n(?=#)|\n(?=\|)", text or ""):
        owasp = sorted({f"A{int(n):02d}:2025" for n in _OWASP_ID_RE.findall(block)})
        if not owasp:
            continue
        for cwe in dict.fromkeys(re.findall(r"\bCWE-\d+\b", block)):
            if cwe in table:
                rows.append({"cwe": cwe, "owasp": owasp, "expected": table[cwe], "consistent": table[cwe] in owasp})
    n = len(rows)
    return {"pairs": rows, "consistent_rate": (sum(r["consistent"] for r in rows) / n) if n else None}


_CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.I)


def cve_report(text: str, expected: Iterable[str]) -> Dict:
    """CVE IDs an answer cites, split into the expected ones and the rest (wrong or invented)."""
    expected = {e.upper() for e in expected}
    cited = list(dict.fromkeys(m.upper() for m in _CVE_RE.findall(text or "")))
    correct = [c for c in cited if c in expected]
    return {"cited": cited, "correct": correct, "wrong": [c for c in cited if c not in expected],
            "recall": len(correct) / len(expected) if expected else None,
            "precision": len(correct) / len(cited) if cited else None}


def apply_grounding(findings: List[Dict], changes: List[Dict]) -> List[Dict]:
    """Findings as the finished report has them, after the engine's control-ID grounding."""
    out = [dict(f) for f in findings]
    for c in changes:
        for f in out:
            if f.get("title") == c["title"] and f.get("framework") == c["framework"] and f.get("control_id") == c["from"]:
                f["control_id"] = c["to"]
                if c["to"] is None:
                    f["framework"] = None
                break
    return out


def severity_spread(findings: List[Dict]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for f in findings:
        sev = str(f.get("severity") or "Unknown")
        counts[sev] = counts.get(sev, 0) + 1
    return counts
