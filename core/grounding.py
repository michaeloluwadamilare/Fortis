"""
Keeps the control IDs Fortis cites tied to its framework library.

- Chat and reports get, besides the retrieved controls, the full list of any
  small framework the question names and an ID + title index of the most cited
  frameworks, so the model has real IDs to cite.
- Report findings whose (framework, control_id) is not in the library are
  re-mapped to the closest control of the same framework.
"""
import logging
import re
from typing import Dict, List, Optional, Tuple

from .config import settings
from .token_utils import count_tokens
from . import vectorstore

logger = logging.getLogger(__name__)

# Frameworks small enough to list in full when the question names them.
_NAMED_FRAMEWORKS = {
    "OWASP_TOP10": re.compile(r"\bowasp\b", re.I),
    "NIST_CSF": re.compile(r"\bcsf\b|cybersecurity framework", re.I),
    "CIS_CONTROLS": re.compile(r"\bcis controls?\b|\bcis v8", re.I),
}
# Frameworks listed as an ID + title index, most cited first.
INDEX_FRAMEWORKS = ["OWASP_TOP10", "NIST_CSF", "CIS_CONTROLS", "NIST_800-53", "CWE_TOP25"]
INDEX_HEADER = "Other controls you may cite (ID and title only):"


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
    return f"[{meta.get('framework')} {meta.get('control_id')}] {control_title(hit)}"


def select_controls(
    question: str, question_hits: List[Dict], budget_tokens: int, index_frameworks: Optional[List[str]] = None
) -> Tuple[List[Dict], List[Dict]]:
    """Controls for a prompt within a token budget: (full entries, index entries).
    Full: every control of a framework the question names, then the retrieved
    hits. Index: ID + title of the INDEX_FRAMEWORKS, so real IDs are on hand."""
    full, index, seen, used = [], [], set(), 0
    candidates = [h for fw in named_frameworks(question) for h in vectorstore.list_framework_controls(fw)]
    for hit in candidates + list(question_hits):
        cost = count_tokens(format_control(hit))
        if _key(hit) not in seen and used + cost <= budget_tokens:
            seen.add(_key(hit))
            full.append(hit)
            used += cost
    used += count_tokens(INDEX_HEADER)
    for fw in INDEX_FRAMEWORKS if index_frameworks is None else index_frameworks:
        entries = [h for h in vectorstore.list_framework_controls(fw) if _key(h) not in seen]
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
    """Re-maps findings whose control ID is not in the library to the closest
    control of the same framework. Edits the findings in place; returns the changes."""
    known = known if known is not None else known_ids()
    changes = []
    for f in findings:
        if not f.framework or not f.control_id or f.control_id in known.get(f.framework, set()):
            continue
        hits = vectorstore.query_frameworks_hybrid(
            f"{f.title}. {f.description}", 1, settings.rerank_candidate_multiplier, framework=f.framework
        )
        new_id = hits[0]["metadata"].get("control_id") if hits else None
        changes.append({"title": f.title, "framework": f.framework, "from": f.control_id, "to": new_id})
        f.control_id = new_id
        if new_id is None:
            f.framework = None
    if changes:
        logger.info("Grounded %d control ID(s) not in the framework library", len(changes))
    return changes
