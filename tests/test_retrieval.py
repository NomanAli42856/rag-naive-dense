from rag.embedders import LSAEmbedder
from rag.pipeline import NaiveRAG


def make(tmp_path):
    return NaiveRAG("data/docs", str(tmp_path / "idx"), LSAEmbedder(), 500, 100, 4)


def test_index_build_save_and_reload(tmp_path):
    rag = make(tmp_path)
    info = rag.build_index()
    assert info["documents"] == 14 and info["chunks"] >= 14
    again = make(tmp_path)  # new object loads the saved index, same top result
    q = "How do I drop duplicate rows in pandas?"
    assert again.retrieve(q)[0]["source"] == rag.retrieve(q)[0]["source"] == "pandas.md"


def test_relevant_document_is_retrieved(tmp_path):
    rag = make(tmp_path)
    cases = {"What are producers and consumers in Kafka?": "data_ingestion.md",
             "Why does a transformer need positional encoding?": "transformer_attention.md",
             "What is a Docker container?": "mlops_docker.md"}
    for q, gold in cases.items():
        assert rag.retrieve(q)[0]["source"] == gold


def test_scores_are_sorted_and_k_is_respected(tmp_path):
    hits = make(tmp_path).retrieve("What is dbt?", k=3)
    assert len(hits) == 3
    assert [h["score"] for h in hits] == sorted((h["score"] for h in hits), reverse=True)
