from core import vectorstore


def test_reupload_replaces_chunks_instead_of_duplicating():
    eid = "reupload-eng"
    vectorstore.add_user_document_chunks(eid, "fw.txt", ["old a", "old b"])
    for _ in range(3):
        vectorstore.add_user_document_chunks(eid, "fw.txt", ["new a", "new b"])
    assert vectorstore.get_document_chunks(eid, "fw.txt") == ["new a", "new b"]


def test_reupload_leaves_other_files_and_engagements_alone():
    vectorstore.add_user_document_chunks("eng-x", "a.txt", ["a1"])
    vectorstore.add_user_document_chunks("eng-x", "b.txt", ["b1"])
    vectorstore.add_user_document_chunks("eng-y", "a.txt", ["y1"])
    vectorstore.add_user_document_chunks("eng-x", "a.txt", ["a2"])
    assert vectorstore.get_document_chunks("eng-x", "a.txt") == ["a2"]
    assert vectorstore.get_document_chunks("eng-x", "b.txt") == ["b1"]
    assert vectorstore.get_document_chunks("eng-y", "a.txt") == ["y1"]
