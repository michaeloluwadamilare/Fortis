"""
Keeps the control IDs Fortis cites tied to its framework library.

- Chat and reports get, besides the retrieved controls, the full list of any
  small framework the question names and an ID + title index of the most cited
  frameworks, so the model has real IDs to cite.
- Report findings whose (framework, control_id) is not in the library are
  re-mapped to the closest control of the same framework.
- OWASP findings whose title names a weakness that OWASP 2025 maps to another
  category are moved to that category (owasp_top10_cwe.json).
"""
import json
import logging
import os
import re
from functools import lru_cache
from typing import Dict, List, Optional, Tuple

from .config import settings
from .token_utils import count_tokens
from . import vectorstore

logger = logging.getLogger(__name__)

# Frameworks small enough to list in full when the question names them.
_NAMED_FRAMEWORKS = {
    "OWASP_TOP10": re.compile(r"\bowasp\b(?!\s+api)", re.I),
    "OWASP_API_TOP10": re.compile(r"\bowasp\s+api\b|\bapi security top\s*10\b", re.I),
    "NIST_CSF": re.compile(r"\bcsf\b|cybersecurity framework", re.I),
    "CIS_CONTROLS": re.compile(r"\bcis controls?\b|\bcis v8", re.I),
}
# Frameworks listed as an ID + title index, most cited first.
INDEX_FRAMEWORKS = ["OWASP_TOP10", "NIST_CSF", "CIS_CONTROLS", "NIST_800-53", "CWE_TOP25"]
INDEX_HEADER = "Other controls you may cite (ID and title only):"


_OWASP_CWE_FILE = os.path.join(os.path.dirname(__file__), "frameworks", "owasp_top10_cwe.json")

# Weakness names -> a CWE that OWASP 2025 maps; only names with one clear CWE.
_WEAKNESS_CWES = [
    (r"\bSSRF\b|server[- ]side request forgery", "CWE-918"),
    (r"(path|directory) traversal", "CWE-22"),
    (r"insecure direct object|\bIDOR\b", "CWE-639"),
    (r"(missing|no|lacks?) (an? )?authori[sz]ation|broken access control", "CWE-862"),
    (r"cross[- ]site request forgery|\bCSRF\b", "CWE-352"),
    (r"open redirect", "CWE-601"),
    (r"sensitive (data|information) exposure|expos\w+ (of )?(sensitive|password hash)", "CWE-200"),
    (r"SQL injection|\bSQLi\b", "CWE-89"),
    (r"command injection", "CWE-78"),
    (r"code injection|eval injection", "CWE-94"),
    (r"cross[- ]site scripting|\bXSS\b", "CWE-79"),
    (r"LDAP injection", "CWE-90"),
    (r"deseriali[sz]", "CWE-502"),
    (r"hard-?coded (crypto\w* |encryption |signing )key", "CWE-321"),
    (r"hard-?coded (\w+ )?(credential|password|secret)", "CWE-798"),
    (r"(credential|password|secret)s?( \w+)? in (the |a )?config", "CWE-260"),
    (r"XML external entit|\bXXE\b", "CWE-611"),
    (r"debug (mode|code)", "CWE-489"),
    (r"brute[- ]force|rate[- ]limit|account lockout", "CWE-307"),
    (r"(missing|no|lacks?) authentication|unauthenticated", "CWE-306"),
    (r"(weak|insecure|unsalted|broken) (password )?hash", "CWE-916"),
    (r"(insufficient|missing|no|disabled) (audit |security )?logging", "CWE-778"),
    (r"stack trace|verbose error", "CWE-209"),
]
_WEAKNESS_RES = [(re.compile(p, re.I), cwe) for p, cwe in _WEAKNESS_CWES]
_CWE_RE = re.compile(r"\bCWE-\d+\b")


@lru_cache(maxsize=1)
def owasp_categories() -> Dict[str, Dict]:
    """OWASP 2025 category -> {"covers": short list, "cwes": mapped CWE IDs}."""
    with open(_OWASP_CWE_FILE, encoding="utf-8") as f:
        return json.load(f)["categories"]


def owasp_category_for_cwe(cwe_id: str) -> Optional[str]:
    return next((cat for cat, c in owasp_categories().items() if cwe_id in c["cwes"]), None)


def _owasp_categories_named(text: str) -> set:
    cwes = set(_CWE_RE.findall(text or "")) | {cwe for pattern, cwe in _WEAKNESS_RES if pattern.search(text or "")}
    return {cat for cat in map(owasp_category_for_cwe, cwes) if cat}


def owasp_fit(title: str, control_id: str) -> Optional[str]:
    """The OWASP 2025 category a finding's title points to, when the cited one fits none of
    the weaknesses the title names and exactly one category does; else None."""
    cats = _owasp_categories_named(title)
    return cats.pop() if len(cats) == 1 and control_id not in cats else None


def _covers(hit: Dict) -> str:
    # index entries only: in full entries the notes replaced category names in answers
    meta = hit["metadata"]
    if meta.get("framework") != "OWASP_TOP10":
        return ""
    entry = owasp_categories().get(meta.get("control_id"))
    return f" (covers: {entry['covers']})" if entry else ""


_SAFEGUARD_RE = re.compile(r"^\d+\.\d+$")


def listed_controls(framework: str) -> List[Dict]:
    """A framework's controls for full lists and the index; CIS safeguards (5.2, ...) come only from retrieval."""
    return [h for h in vectorstore.list_framework_controls(framework)
            if not (framework == "CIS_CONTROLS" and _SAFEGUARD_RE.match(str(h["metadata"].get("control_id"))))]


def index_controls(framework: str) -> List[Dict]:
    """Controls for the ID index; ATT&CK tactics are left to retrieval so the techniques fit (Issue 40)."""
    return [h for h in listed_controls(framework)
            if not (framework == "MITRE_ATTACK" and str(h["metadata"].get("control_id")).startswith("TA"))]


def named_frameworks(text: str) -> List[str]:
    return [fw for fw, pattern in _NAMED_FRAMEWORKS.items() if pattern.search(text or "")]


def _key(hit: Dict) -> Tuple[str, str]:
    meta = hit["metadata"]
    return meta.get("framework"), meta.get("control_id")


def format_control(hit: Dict) -> str:
    meta = hit["metadata"]
    version = meta.get("version")
    suffix = f" ({version})" if version else ""
    return f"[{meta.get('framework')} {meta.get('control_id')}{suffix}] {hit['text']}"


def control_title(hit: Dict) -> str:
    meta = hit["metadata"]
    title = meta.get("title") or meta.get("category")
    if meta.get("framework") == "CWE_TOP25" or not title:
        text = re.sub(r"^\S+:\s*", "", hit["text"])  # "CWE-89: Improper ..." -> "Improper ..."
        title = re.split(r"\. ", text, maxsplit=1)[0][:90]
    return title


def format_index_entry(hit: Dict) -> str:
    meta = hit["metadata"]
    return f"[{meta.get('framework')} {meta.get('control_id')}] {control_title(hit)}{_covers(hit)}"


def select_controls(
    question: str, question_hits: List[Dict], budget_tokens: int, index_frameworks: Optional[List[str]] = None,
    reserve_first: bool = False,
) -> Tuple[List[Dict], List[Dict]]:
    """Controls for a prompt within a token budget: (full entries, index entries).
    Full: every control of a framework the question names, then the retrieved
    hits. Index: ID + title of the INDEX_FRAMEWORKS, so real IDs are on hand."""
    full, index, seen, used = [], [], set(), 0
    frameworks = INDEX_FRAMEWORKS if index_frameworks is None else index_frameworks
    if reserve_first and frameworks:
        # retrieved entries must leave room for the role's main index (Issue 40)
        budget_full = budget_tokens - count_tokens(INDEX_HEADER) - sum(
            count_tokens(format_index_entry(h)) for h in index_controls(frameworks[0]))
    else:
        budget_full = budget_tokens
    candidates = [h for fw in named_frameworks(question) for h in listed_controls(fw)]
    for hit in candidates + list(question_hits):
        cost = count_tokens(format_control(hit))
        if _key(hit) not in seen and used + cost <= budget_full:
            seen.add(_key(hit))
            full.append(hit)
            used += cost
    used += count_tokens(INDEX_HEADER)
    for fw in frameworks:
        entries = [h for h in index_controls(fw) if _key(h) not in seen]
        cost = sum(count_tokens(format_index_entry(h)) for h in entries)
        if used + cost > budget_tokens:
            continue  # whole frameworks only, so a listed framework is complete
        index.extend(entries)
        seen.update(_key(h) for h in entries)
        used += cost
    return full, index


def format_controls(full: List[Dict], index: List[Dict]) -> List[str]:
    lines = [format_control(h) for h in full]
    if index:
        lines.append(INDEX_HEADER)
        lines.extend(format_index_entry(h) for h in index)
    return lines


def known_ids() -> Dict[str, set]:
    ids: Dict[str, set] = {}
    for hit in vectorstore.list_framework_controls():
        fw, cid = _key(hit)
        ids.setdefault(fw, set()).add(cid)
    return ids


def ground_findings(findings, known: Optional[Dict[str, set]] = None) -> List[Dict]:
    """Re-maps findings whose control ID is not in the library (OWASP to the category
    the title names, otherwise the closest control of the same framework), then moves
    OWASP findings to the category their title names. Edits in place; returns the changes."""
    known = known if known is not None else known_ids()
    changes = []
    for f in findings:
        if not f.framework or not f.control_id:
            continue
        if f.control_id not in known.get(f.framework, set()):
            new_id = owasp_fit(f.title, f.control_id) if f.framework == "OWASP_TOP10" else None
            if new_id is None:
                hits = vectorstore.query_frameworks_hybrid(
                    f"{f.title}. {f.description}", 1, settings.rerank_candidate_multiplier, framework=f.framework
                )
                new_id = hits[0]["metadata"].get("control_id") if hits else None
            changes.append({"title": f.title, "framework": f.framework, "from": f.control_id, "to": new_id,
                            "reason": "not in library"})
            f.control_id = new_id
            if new_id is None:
                f.framework = None
                continue
        if f.framework == "OWASP_TOP10":
            fit = owasp_fit(f.title, f.control_id)
            if fit and fit in known.get(f.framework, set()):
                changes.append({"title": f.title, "framework": f.framework, "from": f.control_id, "to": fit,
                                "reason": "OWASP 2025 maps the named weakness here"})
                f.control_id = fit
    if changes:
        logger.info("Re-mapped %d control ID(s) to the framework library", len(changes))
    return changes
