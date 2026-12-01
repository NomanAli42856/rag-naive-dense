import pytest

from rag.chunking import chunk_documents, chunk_text, strip_markdown


def test_chunks_respect_size_and_cover_text():
    text = " ".join(f"word{i}" for i in range(300))
    chunks = chunk_text(text, size=200, overlap=40)
    assert len(chunks) > 3
    assert all(len(c) <= 200 for c in chunks)
    assert chunks[0].startswith("word0") and chunks[-1].endswith("word299")


def test_overlap_repeats_text_between_neighbours():
    text = " ".join(f"w{i}" for i in range(200))
    a, b = chunk_text(text, size=120, overlap=40)[:2]
    assert set(a.split()[-3:]) & set(b.split()[:8])


def test_bad_arguments():
    with pytest.raises(ValueError):
        chunk_text("abc", size=10, overlap=10)
    with pytest.raises(ValueError):
        chunk_text("abc", size=0)


def test_short_text_is_one_chunk_and_metadata_is_kept():
    docs = [{"doc_id": "a.md", "title": "A", "text": "# Title\n\nHello world."}]
    chunks = chunk_documents(docs, 500, 100)
    assert len(chunks) == 1 and chunks[0]["chunk_id"] == "a.md#0" and "#" not in chunks[0]["text"]


def test_strip_markdown():
    assert strip_markdown("# Heading\nBody").splitlines()[0] == "Heading."


def test_chunks_start_on_word_boundaries():
    text = " ".join(f"token{i}" for i in range(150))
    for c in chunk_text(text, size=150, overlap=40):
        assert c.split()[0].startswith("token") and c.split()[-1].startswith("token")
