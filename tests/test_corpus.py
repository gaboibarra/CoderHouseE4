from settings import Settings
from corpus import read_documents, chunk_documents, corpus_hash


def test_corpus_has_eight_documents():
    docs = read_documents()
    assert len(docs) == 8
    assert all(d.metadata["pagina"] == 0 for d in docs)


def test_chunks_have_metadata():
    chunks = chunk_documents(read_documents(), Settings())
    assert len(chunks) >= 8
    assert all({"source", "categoria", "pagina", "documento_id", "chunk_id", "tokens"} <= set(c.metadata) for c in chunks)
    assert all(c.metadata["tokens"] <= 650 for c in chunks)


def test_hash_stable():
    settings = Settings()
    assert corpus_hash(chunk_documents(read_documents(), settings), settings) == corpus_hash(chunk_documents(read_documents(), settings), settings)
