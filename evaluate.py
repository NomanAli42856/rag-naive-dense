"""Measure retrieval quality on data/eval_questions.json (document-level hit@k and MRR)."""
import argparse
import json

from rag.embedders import get_embedder
from rag.pipeline import NaiveRAG


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--embedder", choices=["sbert", "lsa"])
    p.add_argument("--k", type=int, default=4)
    p.add_argument("--questions", default="data/eval_questions.json")
    a = p.parse_args()
    questions = json.load(open(a.questions, encoding="utf-8"))
    rag = NaiveRAG(embedder=get_embedder(a.embedder), k=a.k)
    rag.build_index(save=False)
    hits, rr = 0, 0.0
    for item in questions:
        ranked_docs = []
        for r in rag.retrieve(item["question"], a.k):
            if r["source"] not in ranked_docs:
                ranked_docs.append(r["source"])
        if item["gold_doc"] in ranked_docs:
            hits += 1
            rr += 1.0 / (ranked_docs.index(item["gold_doc"]) + 1)
        else:
            print("MISS:", item["question"], "->", ranked_docs)
    n = len(questions)
    print(f"embedder={rag.embedder.name} k={a.k} questions={n}  hit@{a.k}={hits / n:.2f}  MRR={rr / n:.2f}")


if __name__ == "__main__":
    main()
