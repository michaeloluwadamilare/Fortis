"""Gap-style questions get every chunk of the uploaded documents when they fit the context window."""
from core import rag, vectorstore
from core.config import settings

SECTIONS = [f"Section {i}. Policy text about topic number {i}." for i in range(10)]


def _upload(eng):
    vectorstore.add_user_document_chunks(eng, "policy.txt", SECTIONS)


def test_detects_gap_questions():
    assert rag.is_whole_document_question("What are the biggest security gaps in this policy?")
    assert rag.is_whole_document_question("Which controls are missing?")
    assert rag.is_whole_document_question("Review this policy against ISO 27001")
    assert not rag.is_whole_document_question("What vulnerabilities are in this application?")
    assert not rag.is_whole_document_question("What does the policy say about passwords?")


def test_gap_question_gets_every_chunk_in_order(monkeypatch):
    monkeypatch.setattr(settings, "rag_level", "standard")
    eng = "whole-doc-fits"
    _upload(eng)
    block = rag.build_context_block(eng, "What are the biggest security gaps in this policy?")
    assert "every section is included" in block
    positions = [block.index(f"[policy.txt — chunk {i}]") for i in range(len(SECTIONS))]
    assert positions == sorted(positions)


def test_other_questions_keep_top_k_retrieval(monkeypatch):
    monkeypatch.setattr(settings, "rag_level", "standard")
    eng = "whole-doc-specific"
    _upload(eng)
    block = rag.build_context_block(eng, "What does topic number 3 say?")
    assert "Retrieved excerpts" in block and "sections reviewed" not in block
    assert block.count("[policy.txt — chunk") == settings.top_k_user_doc


def test_falls_back_to_excerpts_with_warning_when_too_large(monkeypatch):
    monkeypatch.setattr(settings, "rag_level", "standard")
    monkeypatch.setattr(settings, "n_ctx", 3600)  # leaves a budget of 16 tokens
    eng = "whole-doc-too-big"
    _upload(eng)
    block = rag.build_context_block(eng, "What are the gaps in this policy?")
    assert "not in the sections reviewed" in block
    assert block.count("[policy.txt — chunk") == settings.top_k_user_doc


def test_chat_history_counts_against_the_budget(monkeypatch):
    monkeypatch.setattr(settings, "rag_level", "standard")
    eng = "whole-doc-history"
    _upload(eng)
    history = [{"role": "user", "content": "x" * 4 * settings.n_ctx}]
    messages = rag.build_chat_messages(eng, "What are the gaps in this policy?", history)
    assert "not in the sections reviewed" in messages[-1]["content"]


def test_complete_document_gets_the_gap_review_areas(monkeypatch):
    monkeypatch.setattr(settings, "rag_level", "standard")
    eng = "whole-doc-review"
    _upload(eng)
    block = rag.build_context_block(eng, "What are the biggest security gaps in this policy?")
    review = block.index("How to review a complete document for gaps")
    assert block.index(f"[policy.txt — chunk {len(SECTIONS) - 1}]") < review
    assert "CIS-1 Inventory and Control of Enterprise Assets" in block[review:]
    assert "GV.SC" in block[review:]


def test_excerpts_get_no_gap_review(monkeypatch):
    monkeypatch.setattr(settings, "rag_level", "standard")
    monkeypatch.setattr(settings, "n_ctx", 3600)
    eng = "whole-doc-review-too-big"
    _upload(eng)
    block = rag.build_context_block(eng, "What are the gaps in this policy?")
    assert "not in the sections reviewed" in block
    assert "How to review a complete document" not in block
