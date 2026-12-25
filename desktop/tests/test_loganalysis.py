import io

import pytest
from fastapi.testclient import TestClient

from core import loganalysis as la, rag, store, vectorstore


def _combined(ip, user, minute, second, method, path, status, size, ua="Mozilla/5.0"):
    return (f'{ip} - {user} [03/Jan/2027:10:{minute:02d}:{second:02d} +0000] "{method} {path} HTTP/1.1" '
            f'{status} {size} "-" "{ua}"')


SPRAY = "\n".join(
    [_combined(f"192.0.2.{10 + i % 4}", f"user{i}", 0, i * 3, "POST", "/oauth/token", 401, 60, "Go-http-client/1.1")
     for i in range(8)]
    + [_combined("192.0.2.12", "ops", 1, 0, "POST", "/oauth/token", 200, 400, "Go-http-client/1.1")])

BENIGN = "\n".join(_combined("198.51.100.5", "-", 2, i, "GET", "/products?page=1", 200, 5000) for i in range(10))


def test_reads_combined_and_key_value_formats():
    combined = la.parse(_combined("192.0.2.1", "alice", 0, 1, "GET", "/a", 200, 512, "curl/8.4.0"))[0]
    assert (combined["ip"], combined["user"], combined["status"], combined["bytes"], combined["ua"]) == \
        ("192.0.2.1", "alice", 200, 512, "curl/8.4.0")
    kv = la.parse('203.0.113.9 [24/Nov/2026:02:14:00 +0000] "PATCH /v2/users/7 HTTP/1.1" 200 '
                  'user="a@b.example" body={"role":"admin"} ua="python-requests/2.31"')[0]
    assert (kv["user"], kv["body"], kv["ua"]) == ("a@b.example", '{"role":"admin"}', "python-requests/2.31")


def test_configs_and_code_are_not_logs():
    assert not la.is_access_log("server {\n listen 80;\n location / {}\n}\n" * 3)
    assert not la.is_access_log("def f():\n    return 1\n" * 5)
    assert la.is_access_log(BENIGN)


def test_spraying_across_rotating_addresses_is_one_finding_with_the_success():
    found = la.detect(la.parse(SPRAY))
    assert len(found) == 1 and found[0]["kind"] == "auth"
    text = found[0]["text"]
    assert "8 failures from 4 addresses" in text and "rotating source addresses" in text
    assert "then success from 192.0.2.12 as ops" in text


def test_uuid_enumeration_injection_and_traversal():
    ids = ["3f2b8c1e-9d4a-4e2b-8f1a-0c6d5e4b3a21", "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
           "0f9e8d7c-6b5a-4c3d-9e2f-1a0b9c8d7e6f", "5a4b3c2d-1e0f-4a9b-8c7d-6e5f4a3b2c1d",
           "9c8b7a6d-5e4f-4d3c-8b2a-1f0e9d8c7b6a"]
    log = "\n".join([_combined("192.0.2.50", "-", 3, i, "GET", f"/api/orders/{u}", 200, 900) for i, u in enumerate(ids)]
                    + [_combined("198.51.100.9", "-", 4, 0, "GET", "/api/search?q=x%27%20UNION%20SELECT%201--", 200, 70),
                       _combined("198.51.100.9", "-", 4, 5, "GET", "/download?f=..%2F..%2Fetc%2Fpasswd", 200, 1834)])
    kinds = {f["kind"]: f["text"] for f in la.detect(la.parse(log))}
    assert "5 different /api/orders/{id} objects" in kinds["enumeration"]
    assert "UNION SELECT" in kinds["injection"]
    assert "../../etc/passwd 1834 bytes" in kinds["traversal"]


def test_large_response_is_flagged_even_without_other_sizes():
    log = BENIGN.replace("200 5000", "200 -") + "\n" + _combined("192.0.2.7", "-", 5, 0, "GET", "/export", 200, 52_000_000)
    assert any(f["kind"] == "volume" and "52,000,000 bytes" in f["text"] for f in la.detect(la.parse(log)))


def test_benign_traffic_has_no_findings():
    assert la.detect(la.parse(BENIGN)) == []
    assert "no attack pattern detected" in la.analyse("shop.log", BENIGN)


@pytest.fixture
def client():
    from server.app import app

    with TestClient(app) as c:  # startup creates the tables
        yield c


def test_stored_logs_reach_the_chat_context(client, monkeypatch):
    from core.config import settings
    monkeypatch.setattr(settings, "rag_level", "standard")
    eng = store.create_engagement("Log Client", "Log analysis")["id"]
    vectorstore.add_user_document_chunks(eng, "auth.log", [SPRAY])
    store.keep_if_access_log(eng, "auth.log", SPRAY)
    ctx = rag.build_context_block(eng, "What attacks are in these logs?", role="general")
    assert la.HEADER in ctx and "then success from 192.0.2.12 as ops" in ctx
    assert ctx.index(la.HEADER) < ctx.index("=== Relevant framework controls ===")
    store.keep_if_access_log(eng, "auth.log", "not a log any more")
    assert la.HEADER not in rag.build_context_block(eng, "What attacks are in these logs?", role="general")


def test_upload_keeps_logs_and_deleting_the_engagement_drops_them(client):
    eng = client.post("/engagements", json={"client_name": "Upload Client", "engagement_name": "Logs"}).json()["id"]
    r = client.post("/upload", data={"engagement_id": eng}, files={"file": ("edge.log", io.BytesIO(SPRAY.encode()), "text/plain")})
    assert r.status_code == 200
    assert list(store.get_log_texts(eng, ["edge.log"])) == ["edge.log"]
    store.delete_engagement(eng)
    assert store.get_log_texts(eng, ["edge.log"]) == {}


def test_long_logs_give_way_to_their_analysis(client, monkeypatch):
    from core.config import settings
    from core.ingestion import chunk_text_enriched
    monkeypatch.setattr(settings, "rag_level", "standard")
    log = SPRAY + "\n" + "\n".join(
        _combined(f"198.51.100.{i % 200}", "-", 10 + i // 60 % 40, i % 60, "GET", f"/products?page={i}", 200, 5000)
        for i in range(600))
    eng = store.create_engagement("Log Client", "Long log")["id"]
    chunks = chunk_text_enriched(log, "big.log")
    vectorstore.add_user_document_chunks(eng, "big.log", chunks)
    store.keep_if_access_log(eng, "big.log", log)
    ctx = rag.build_context_block(eng, "What attacks are in these logs?", role="general")
    kept = ctx.count("[big.log — chunk")
    assert la.HEADER in ctx and "then success from 192.0.2.12 as ops" in ctx
    assert 1 <= kept < min(len(chunks), settings.top_k_user_doc)
