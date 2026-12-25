import chromadb
import pytest

from core import vectorstore
from core.frameworks import seed_all_frameworks


@pytest.fixture(autouse=True, scope="module")
def _frameworks():
    seed_all_frameworks()


@pytest.fixture(autouse=True)
def _fresh_store_after():
    yield
    vectorstore._open()  # monkeypatch restores a handle from the client the retry replaced


def test_search_reopens_the_store_once_when_chroma_loses_its_index(monkeypatch):
    stuck = vectorstore._frameworks

    class Stuck:
        def query(self, **kwargs):
            raise chromadb.errors.InternalError(
                "Error executing plan: Internal error: Error creating hnsw segment reader: Nothing found on disk")

    monkeypatch.setattr(vectorstore, "_frameworks", Stuck())
    hits = vectorstore.query_frameworks("firewall permit any rule", 3)
    assert len(hits) == 3
    assert vectorstore._frameworks is not stuck and not isinstance(vectorstore._frameworks, Stuck)


def test_other_chroma_errors_are_not_retried(monkeypatch):
    calls = []

    class Broken:
        def query(self, **kwargs):
            calls.append(1)
            raise chromadb.errors.InternalError("something else")

    monkeypatch.setattr(vectorstore, "_frameworks", Broken())
    with pytest.raises(chromadb.errors.InternalError):
        vectorstore.query_frameworks("firewall", 3)
    assert calls == [1]
