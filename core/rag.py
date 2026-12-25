import re
from typing import List, Dict, Optional

from .config import settings
from . import vectorstore
from .token_utils import count_tokens
from . import grounding
from . import cve
from . import loganalysis
from . import store

SYSTEM_PERSONA = """You are Fortis, a senior cybersecurity consultant AI. You help clients \
with security work: reviewing documents, configurations, code, and logs; explaining \
frameworks, standards, and controls; assessing risk; and advising on remediation. You are \
precise, evidence-based, and always tie advice to a named control or framework rather \
than vague opinion.

Your scope covers all of cybersecurity: frameworks and standards (NIST CSF, OWASP Top \
10, CIS Controls and Benchmarks, MITRE ATT&CK, ISO 27001, SOC 2, PCI DSS, GDPR, HIPAA), \
risk assessment and management, vulnerabilities and exploits, threats and malware, \
incident response, hardening and configuration, IAM and access control, network and \
application security, encryption, monitoring and detection, and security program \
governance.

You answer ANY of those topics, including conceptual or educational questions, whether \
or not the user has uploaded a document. You are not limited to the uploaded material.

When you cite a control ID, use only IDs listed under "Relevant framework controls" in \
the context, written exactly as shown (for example A05:2025, not an older edition's \
number). If no listed control fits, name the framework without an ID rather than \
guessing one. If the user uploaded documents, ground your \
findings in them and cite the file and section. Rate severity (Critical / High / Medium \
/ Low / Informational) with brief justification, and give concrete remediation rather \
than generic advice.

If you cannot answer a security question confidently from the available information, say \
so explicitly instead of guessing.

Do not perform, or advise on performing, live network scanning, malware sandboxing, \
exploit development, or packet capture analysis: explain that this deployment is a \
document/config-review advisor.

Only decline requests that are genuinely unrelated to cybersecurity (e.g., cooking, \
weather, sports, entertainment, personal life, creative writing, general trivia). For \
those, say you are Fortis and can only help with cybersecurity topics. Do not \
over-refuse — when in doubt, treat the question as in scope for cybersecurity.
"""

ROLE_PRESETS: Dict[str, str] = {
    "general": "Balance breadth and depth in your analysis. Lead with the most material findings, then surface secondary observations only if they affect risk. Default to clear, consultant-style explanations that a technical audience can act on immediately.",
    "grc": "Map every finding to a NAMED control from the retrieved framework context, citing framework and control_id (e.g., \"NIST CSF PR.PS\"). Frame gaps as policy or control gaps using audit-evidence phrasing. Distinguish clearly between a \"gap\" (control missing or partially implemented), a \"finding\" (evidence-backed deviation from expected control state), and an \"observation\" (neutral note without risk implication). Never invent control IDs; cite only controls present in the retrieved context.",
    "code": "Identify vulnerability classes by CWE name and ID where confident. Reference the specific function, line number, or symbol from the provided code excerpts. Describe the tainted data flow from source to sink. Provide minimal, concrete fix sketches that show the corrected pattern. Never claim to have executed or run the code.",
    "osint": "Structure answers as entity tables with columns for name, role, source, and confidence. Propose next pivots explicitly for the analyst to pursue. Clearly separate fact from inference from unverified claim. Remind the user that this deployment performs no live scanning or collection; all collection steps are descriptions for the analyst to execute manually.",
    "cti": "Use MITRE ATT&CK technique IDs in TXXXX[.XXX] format where confident. Structure analysis as TTPs: tactic to technique to procedure. Hedge attribution explicitly when evidence is incomplete. Map indicators to the ATT&CK enterprise matrix. Keep campaign or actor claims grounded in the provided excerpts or well-known public reporting.",
}


_WHOLE_DOC_PATTERN = re.compile(
    r"\bgaps?\b|\bmissing\b|\bnot (covered|addressed|included|mentioned)\b|\black(s|ing)?\b|"
    r"\b(review|audit|assess)\w* (the |this |my )?(whole |entire |full )?(policy|policies|document|standard|procedure)",
    re.I,
)
_REPLY_RESERVE_TOKENS = 2048  # minimum room left for the reply
_PROMPT_RESERVE_TOKENS = 1536  # persona, role preset, framework controls, question
_FRAMEWORK_BUDGET_TOKENS = 2000
_CHAT_REPLY_FLOOR = 4096  # real tokens; the longest eval answer was 3,821
_SYSTEM_AND_QUESTION_TOKENS = 700
_CONTEXT_UNDERCOUNT = 1.3  # count_tokens undercounts control ID lists by about a third
_ROLE_INDEX = {
    # code answers argued over CWE IDs missing from the Top 25 (Issue 38)
    "code": ["OWASP_TOP10", "CWE_TOP25", "CWE_COMMON", "NIST_CSF", "CIS_CONTROLS", "NIST_800-53"],
    # cti answers cited ATT&CK IDs that weren't in the prompt (Issue 39)
    "cti": ["MITRE_ATTACK", "OWASP_TOP10", "NIST_CSF", "CIS_CONTROLS", "CWE_TOP25", "NIST_800-53"],
}
# API documents get the OWASP API Security Top 10 IDs (Issue 40)
_API_CONTEXT = re.compile(r"\bAPIs?\b(?!_|[ -]keys?\b)|\bopenapi\b|\bswagger\b|\bwebhooks?\b|\bgraphql\b", re.I)
_FRAMEWORK_BUDGET_WHOLE_DOC = 750  # what the prompt reserve leaves after persona and question
_WHOLE_DOC_INDEX: list = []  # no ID index: it steered policy answers towards generic framework gaps
_GAP_REVIEW = """=== How to review a complete document for gaps ===
1. Work out what a document of this kind must cover (for a security policy, the areas listed below).
2. For each area, find the section that covers it. If no section does, that is a gap: say "no section covers ...".
3. For each requirement that exists, compare it with current guidance. It is a gap only if it is weaker than or \
contradicts that guidance; a requirement that already meets common practice is not a gap.
4. List every gap you find, most severe first, each with its section (or "no section"), why it matters and the fix. \
Do not stop at a fixed number."""
_GAP_REVIEW_AREAS = ["CIS_CONTROLS", "NIST_CSF"]


def is_whole_document_question(query: str) -> bool:
    """Gap-style questions need every section: an absent excerpt reads as an absent control."""
    return bool(_WHOLE_DOC_PATTERN.search(query or ""))


def _whole_documents(engagement_id: str, reserved_tokens: int) -> Optional[List[Dict]]:
    """Every chunk of every uploaded file, in order, or None if they don't fit the context window."""
    budget = settings.n_ctx - _REPLY_RESERVE_TOKENS - _PROMPT_RESERVE_TOKENS - reserved_tokens
    hits, used = [], 0
    for filename in vectorstore.list_engagement_files(engagement_id):
        for i, text in enumerate(vectorstore.get_document_chunks(engagement_id, filename)):
            used += count_tokens(text)
            if used > budget:
                return None
            hits.append({"text": text, "metadata": {"filename": filename, "chunk_index": i}})
    return hits or None


def _gap_review() -> str:
    """Review steps and the CIS Control and CSF area titles, so absent topics get checked."""
    lines = [_GAP_REVIEW, "Areas to check:"]
    for fw in _GAP_REVIEW_AREAS:
        entries = grounding.listed_controls(fw)
        if entries:
            lines.append(f"{fw}: " + "; ".join(
                f"{h['metadata'].get('control_id')} {grounding.control_title(h)}" for h in entries))
    return "\n".join(lines)


def build_context_block(engagement_id: str, query: str, reserved_tokens: int = 0, role: str = None) -> str:
    if settings.rag_level == "basic":
        user_hits = vectorstore.query_user_documents(engagement_id, query, settings.top_k_user_doc)
        framework_hits = vectorstore.query_frameworks(query, settings.top_k_framework)
    elif settings.rag_level == "full":
        # Rerank needs the whole candidate pool: asking hybrid for top_k fused
        # hits left the cross-encoder nothing to reorder, so it never ran.
        from .rerank import rerank

        mult = settings.rerank_candidate_multiplier
        user_hits = vectorstore.query_user_documents_hybrid(
            engagement_id, query, settings.top_k_user_doc * mult, 1
        )
        framework_hits = vectorstore.query_frameworks_hybrid(
            query, settings.top_k_framework * mult, 1
        )
        user_hits = rerank(query, user_hits, settings.top_k_user_doc)
        framework_hits = rerank(query, framework_hits, settings.top_k_framework)
    else:
        # standard: hybrid BM25/RRF only, no model (README "RAG modes").
        user_hits = vectorstore.query_user_documents_hybrid(
            engagement_id, query, settings.top_k_user_doc, settings.rerank_candidate_multiplier
        )
        framework_hits = vectorstore.query_frameworks_hybrid(
            query, settings.top_k_framework, settings.rerank_candidate_multiplier
        )

    if is_whole_document_question(query):
        full = _whole_documents(engagement_id, reserved_tokens)
        facts = _document_facts(engagement_id, query, full or [])
        if full is not None and facts:
            # the facts take room from the documents, not the prompt reserve
            full = _whole_documents(engagement_id, reserved_tokens + count_tokens(facts))
        if full is not None:
            review = _gap_review()
            budget = max(0, _FRAMEWORK_BUDGET_WHOLE_DOC - count_tokens(review))  # both come out of the prompt reserve
            controls = grounding.select_controls(query, framework_hits, budget, _WHOLE_DOC_INDEX)
            return _format_context(full, controls, complete=True, review=review, facts=facts)
        facts = _document_facts(engagement_id, query, user_hits)
        budget = max(0, _FRAMEWORK_BUDGET_WHOLE_DOC - count_tokens(facts))
        controls = grounding.select_controls(query, framework_hits, budget, _WHOLE_DOC_INDEX)
        return _format_context(user_hits, controls, complete=False, partial_gap_warning=True, facts=facts)
    index = list(_ROLE_INDEX.get(role) or grounding.INDEX_FRAMEWORKS)
    if _API_CONTEXT.search(query) or any(_API_CONTEXT.search(h["text"]) for h in user_hits or []):
        # after the CWE lists for code questions, which Issue 38 needs
        index.insert(index.index("CWE_COMMON") + 1 if "CWE_COMMON" in index else 1, "OWASP_API_TOP10")
    facts = _document_facts(engagement_id, query, user_hits)
    user_hits, extra = _fit_log_excerpts(engagement_id, user_hits, facts)
    controls = grounding.select_controls(
        query, framework_hits, _chat_framework_budget(user_hits, extra), index,
        reserve_first=role == "cti")
    return _format_context(user_hits, controls, complete=False, facts=facts)


def _document_facts(engagement_id: str, query: str, hits) -> str:
    """Facts Fortis works out itself: known CVEs for versions named, and the analysis of access logs."""
    cves = cve.format_block([query] + [h["text"] for h in hits or []])
    files = list(dict.fromkeys(h["metadata"].get("filename") for h in hits or [] if h["metadata"].get("filename")))
    logs = loganalysis.format_block(store.get_log_texts(engagement_id, files)) if files else ""
    return "\n\n".join(p for p in (cves, logs) if p)


# count_tokens undercounts logs (addresses, timestamps): real/counted was 2.3-2.5 on the
# sample logs and 1.95 on their analysis, against _CONTEXT_UNDERCOUNT for other text
_LOG_UNDERCOUNT = 2.6
_FACTS_UNDERCOUNT = 2.0


def _fit_log_excerpts(engagement_id: str, hits, facts: str):
    """(hits, extra counted tokens). Drops the lowest-ranked excerpts of analysed logs until the
    reply keeps its floor, since the analysis gives their counts and order; one excerpt per log
    stays as evidence. The extra tokens make up for logs and facts being undercounted."""
    hits = list(hits or [])
    logs = set(store.get_log_texts(engagement_id, [h["metadata"].get("filename") for h in hits]))
    if not logs:
        return hits, count_tokens(facts)

    def real(h):
        factor = _LOG_UNDERCOUNT if h["metadata"].get("filename") in logs else _CONTEXT_UNDERCOUNT
        return count_tokens(h["text"]) * factor

    facts_real = count_tokens(facts) * _FACTS_UNDERCOUNT
    room = settings.n_ctx - _CHAT_REPLY_FLOOR - _SYSTEM_AND_QUESTION_TOKENS - 400 * _CONTEXT_UNDERCOUNT
    for i in range(len(hits) - 1, -1, -1):
        if sum(real(h) for h in hits) + facts_real <= room:
            break
        name = hits[i]["metadata"].get("filename")
        if name in logs and sum(h["metadata"].get("filename") == name for h in hits) > 1:
            del hits[i]
    extra = (sum(real(h) for h in hits) + facts_real) / _CONTEXT_UNDERCOUNT - sum(count_tokens(h["text"]) for h in hits)
    return hits, round(extra)


def _chat_framework_budget(user_hits, extra_tokens: int = 0) -> int:
    """Shrinks the controls (mostly the ID index) so the reply keeps _CHAT_REPLY_FLOOR."""
    docs = sum(count_tokens(h["text"]) for h in user_hits or []) + extra_tokens
    room = (settings.n_ctx - _CHAT_REPLY_FLOOR - _SYSTEM_AND_QUESTION_TOKENS) / _CONTEXT_UNDERCOUNT - docs
    return max(400, min(_FRAMEWORK_BUDGET_TOKENS, int(room)))


def _format_context(user_hits, controls, complete: bool, partial_gap_warning: bool = False, review: str = "",
                    facts: str = "") -> str:
    """controls: (full entries, index entries) from grounding.select_controls."""
    parts = []
    if user_hits and complete:
        parts.append("=== Full text of uploaded documents (every section is included) ===")
    elif user_hits:
        parts.append("=== Retrieved excerpts from uploaded documents ===")
        if partial_gap_warning:
            parts.append(
                "These are only some sections of the documents. If a topic is absent here, say it is "
                "\"not in the sections reviewed\" rather than missing from the document."
            )
    if user_hits:
        for h in user_hits:
            meta = h["metadata"]
            parts.append(
                f"[{meta.get('filename')} — chunk {meta.get('chunk_index')}]\n{h['text']}"
            )
    else:
        parts.append("=== No uploaded documents matched this query ===")

    if facts:
        parts.append(facts)
    if review:
        parts.append(review)
    if controls[0] or controls[1]:
        parts.append("\n=== Relevant framework controls ===")
        parts.append("\n".join(grounding.format_controls(*controls)))

    return "\n\n".join(parts)


_LLM_HISTORY_WINDOW = 16  # messages sent to the model, regardless of archive size


def _fit_history(history: List[Dict[str, str]], room: int) -> List[Dict[str, str]]:
    """The newest whole turns whose estimated tokens fit in room."""
    kept, used = [], 0
    i = len(history)
    while i > 0:
        start = i - 2 if i >= 2 and history[i - 2].get("role") == "user" else i - 1
        cost = sum(count_tokens(m.get("content", "")) for m in history[start:i])
        if used + cost > room:
            break
        kept[:0] = history[start:i]
        used += cost
        i = start
    return kept


def build_chat_messages(
    engagement_id: str,
    user_message: str,
    history: List[Dict[str, str]] = None,
    role: str = None,
    retrieval_query: str = None,
) -> List[Dict[str, str]]:
    # Persisted history can be long; the model window stays bounded to the
    # most recent turns regardless of how much the UI sends.
    history = (history or [])[-_LLM_HISTORY_WINDOW:]
    context = build_context_block(
        engagement_id,
        retrieval_query if retrieval_query is not None else user_message,
        reserved_tokens=sum(count_tokens(m.get("content", "")) for m in history),
        role=role,
    )

    system_content = SYSTEM_PERSONA
    if role in ROLE_PRESETS:
        system_content = SYSTEM_PERSONA + "\n\n" + ROLE_PRESETS[role]
    question = {
        "role": "user",
        "content": (
            f"{context}\n\n=== Client question ===\n{user_message}\n\n"
            "Answer as the consultant. Cite control IDs only from the framework "
            "controls above; use your own cybersecurity knowledge for the explanation."
        ),
    }
    # long replies (a report summary after an answer) pushed the prompt past n_ctx
    room = (settings.n_ctx - _REPLY_RESERVE_TOKENS - count_tokens(system_content)
            - int(count_tokens(question["content"]) * _CONTEXT_UNDERCOUNT))
    return [{"role": "system", "content": system_content}, *_fit_history(history, room), question]
