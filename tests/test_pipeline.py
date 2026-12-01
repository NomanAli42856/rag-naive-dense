from rag.embedders import LSAEmbedder, SBertEmbedder
from rag.pipeline import NaiveRAG


def test_end_to_end_with_offline_components(tmp_path):
    rag = NaiveRAG("data/docs", str(tmp_path / "i"), LSAEmbedder(), k=3)
    res = rag.answer("What separates storage from compute in Snowflake?", provider="extractive")
    assert res["sources"][0]["source"] == "data_warehouse_snowflake.md"
    assert "storage" in res["answer"].lower() and len(res["sources"]) == 3


def test_sbert_gives_a_helpful_error_when_library_missing(monkeypatch):
    import builtins
    real = builtins.__import__

    def fake(name, *a, **k):
        if name.startswith("sentence_transformers"):
            raise ImportError("missing")
        return real(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", fake)
    try:
        SBertEmbedder().encode(["x"])
        raise AssertionError("expected ImportError")
    except ImportError as e:
        assert "lsa" in str(e)


def test_stale_index_is_rebuilt_when_documents_change(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.md").write_text("# A\n\nCats purr when they are happy and relaxed at home.")
    (docs / "b.md").write_text("# B\n\nRockets burn fuel to reach orbit around the planet.")
    idx = str(tmp_path / "idx")
    NaiveRAG(str(docs), idx, LSAEmbedder(), k=1).build_index()
    (docs / "c.md").write_text("# C\n\nVolcanoes erupt molten lava and ash into the sky above.")
    fresh = NaiveRAG(str(docs), idx, LSAEmbedder(), k=1)
    assert fresh.retrieve("volcano lava eruption")[0]["source"] == "c.md"


def test_extractive_answer_has_no_repeated_sentences():
    from rag.llm import extractive_answer
    ctx = [{"source": "x", "text": "Pandas drop duplicate rows with drop_duplicates always."}, {"source": "y", "text": "Pandas drop duplicate rows with drop_duplicates always. Other things follow here."}]
    assert extractive_answer("drop duplicate rows pandas", ctx).count("drop_duplicates always") == 1
