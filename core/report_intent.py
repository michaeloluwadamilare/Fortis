"""
Shared report-intent handling for every chat path (REST /chat, /chat/stream,
the orchestrator, slash commands). Detection, reply formatting, and the
placeholder-report gate live here so the direct route (/report/generate) and
the conversational path cannot drift apart.

Slash-command compatibility: the chat UI only treats "/report" as a report
request. Its detector (looksLikeReportRequest) only starts the progress poll,
which stays hidden until a report runs, so it may be looser than this one.
"""
import os
import re
import uuid
from datetime import datetime
from typing import Dict, Optional

from .config import settings

_RENDERERS = {}  # populated lazily by core.routers.report to avoid cycles

_ACTIONS = r"generate|create|give|make|produce|write|export|download|build"
_REPORT_ACTION_RE = re.compile(r"\b(" + _ACTIONS + r")\b")
# Deliberately excludes "summary"/"document" alone: "make a summary of this
# document" is a chat request, not an export. Explicit formats, "report",
# "deck"/"presentation", or "write-up" indicate a deliverable file.
_REPORT_DELIVERABLE_RE = re.compile(
    r"\b(report|deck|presentation|docx|pptx|pdf|write-?up)\b"
)
_PPTX_HINTS = ("pptx", "powerpoint", "slide", "deck", "presentation")
_FILE_BASE_RE = re.compile(r"[^A-Za-z0-9._-]+")


def detect_report_request(text: str, default_format: str = "docx") -> Optional[str]:
    """Returns 'docx' | 'pptx' | 'pdf' when the message asks for an exportable
    report, else None. Shared by all entry points; the UI mirrors this logic
    client-side only to decide when to show the progress bar."""
    t = (text or "").lower()
    if not (_REPORT_ACTION_RE.search(t) and _REPORT_DELIVERABLE_RE.search(t)):
        return None
    if not any(_asks_for_report(c, first) for c, first in _clauses(t)):
        return None  # e.g. "What should I write in the report?" is a question about one
    if any(k in t for k in _PPTX_HINTS):
        return "pptx"
    if "pdf" in t:
        return "pdf"
    return default_format


_WH_WORDS = r"what|which|why|how|who|where|when|is|are|does|do|can|could|should|would|will"
_ASK_WORDS = r"explain|describe|compare|tell me"
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.?!])\s+|\n+")
_CONJUNCTION_SPLIT_RE = re.compile(
    r"\s*[,;]?\s+(?:and|then|also|plus)\s+(?:also\s+|then\s+)?"
    r"(?=(?:please\s+)?(?:" + _ACTIONS + "|" + _WH_WORDS + "|" + _ASK_WORDS + r")\b)",
    re.I,
)
_LEAD_RE = re.compile(r"^(?:and|also|then|plus|but)\b[\s,]*", re.I)
_ASK_RE = re.compile(r"^(?:" + _ASK_WORDS + r")\b", re.I)
_WH_RE = re.compile(r"^(?:" + _WH_WORDS + r")\b", re.I)


_POLITE_RE = re.compile(r"^(?:can|could|would|will)\s+(?:you|i|we)\b|^(?:is it possible|are you able)\b", re.I)


def _clauses(text: str):
    """(clause, starts its sentence) for each sentence and conjunction-joined part."""
    for sentence in _SENTENCE_SPLIT_RE.split(text or ""):
        for i, part in enumerate(_CONJUNCTION_SPLIT_RE.split(sentence.strip())):
            clause = _LEAD_RE.sub("", part.strip())
            if clause:
                yield clause, i == 0


def _asks_for_report(clause: str, starts_sentence: bool) -> bool:
    if not (_REPORT_ACTION_RE.search(clause) and _REPORT_DELIVERABLE_RE.search(clause)):
        return False
    return not (starts_sentence and _WH_RE.match(clause) and not _POLITE_RE.match(clause))


def _is_question(clause: str, starts_sentence: bool) -> bool:
    # "...and is short" or "...and how to fix them" stay part of the report request
    return clause.endswith("?") or bool(_ASK_RE.match(clause)) or (starts_sentence and bool(_WH_RE.match(clause)))


REPORT_SEPARATOR = "\n\n---\n\n"  # between the answer and the report summary


def split_report_message(text: str):
    """(text for the report, question to answer in chat or None). A message such
    as "Which rule is riskiest? Also generate a PDF report." asks for both."""
    report, questions = [], []
    for clause, first in _clauses(text):
        if not _asks_for_report(clause, first) and _is_question(clause, first):
            questions.append(clause)
        else:
            report.append(clause)
    if not report or not questions:
        return text, None
    return " ".join(report), " ".join(questions)


def register_renderer(fmt: str, renderer) -> None:
    _RENDERERS[fmt] = renderer


def render_to_report_dir(report, fmt: str, engagement_id: str) -> str:
    """Renders *report* into settings.report_dir and returns the filename."""
    renderer = _RENDERERS.get(fmt)
    if renderer is None:
        raise ValueError(f"format must be one of {sorted(_RENDERERS)}")
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    base = _FILE_BASE_RE.sub("-", (engagement_id or "report").lower())[:40].strip("-") or "report"
    filename = f"{base}_{stamp}_{uuid.uuid4().hex[:6]}.{fmt}"
    output_path = os.path.join(settings.report_dir, filename)
    renderer(report, output_path)
    return filename


def stub_gate_message() -> str:
    """Canonical placeholder-report gate message; the single source of truth
    for every report entry path (HTTP router, chat intents, orchestrator)."""
    return (
        "No model is loaded, so this report would contain placeholder (stub) data "
        "and must not be delivered to a client. Download a model via the Model dialog, "
        "or retry with allow_stub=true to acknowledge placeholder output."
    )


def chat_stub_gate_reply() -> str:
    """Chat-surface variant of the gate: no allow_stub toggle exists in a
    conversation, so the message drops the API-specific hint. No report is
    generated and nothing is written to the reports folder."""
    return (
        "⚠️ No model is loaded, so this report would contain placeholder (stub) "
        "data and must not be delivered to a client. Open the **Model** dialog "
        "to download/load a model, then ask again."
    )


def is_stub_backend() -> bool:
    try:
        import engine
        return engine.get_backend() == "stub" or (
            engine.get_backend() == "auto" and engine._resolve() == "stub"
        )
    except Exception:
        return True


def enforce_stub_gate(allow_stub: bool) -> None:
    if is_stub_backend() and not allow_stub:
        raise ValueError(stub_gate_message())


def format_report_reply(result: Dict, is_stub: bool) -> str:
    """Markdown reply shown in the chat after a report is generated."""
    eng = result.get("engagement", {})
    warning = ""
    if is_stub:
        warning = (
            "**WARNING: Placeholder report** — no model is loaded, so this report "
            "contains stub data and must not be delivered to a client.\n\n"
        )
    return (
        f"{warning}**Security report generated** for {eng.get('client_name', '')} — "
        f"{eng.get('engagement_name', '')} ({result['format'].upper()})\n\n"
        f"- Findings: {result['findings_count']}\n"
        f"- Overall risk rating: **{result['overall_risk_rating']}**\n"
        f"- [Download the report]({result['download_url']})"
    )
