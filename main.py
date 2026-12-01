import argparse
import json
import sys,os
from pathlib import Path

def load_env_file(path=None):
    path = Path(path) if path else Path(__file__).resolve().parent / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


load_env_file()

from rag.embedders import get_embedder
from rag.pipeline import NaiveRAG


def show(result):
    print(f"\nQuestion: {result['question']}\n")
    print("Answer:", result["answer"], "\n")
    print("Retrieved context:")
    for s in result["sources"]:
        preview = s["text"][:110].replace("\n", " ")
        print(f"  [{s['rank']}] {s['source']:<30} score={s['score']:.3f}  {preview}...")


def main():
    p = argparse.ArgumentParser(description="Naive (dense) RAG over a folder of documents")
    p.add_argument("command", choices=["index", "ask", "chat"])
    p.add_argument("question", nargs="?", help="question text for the 'ask' command")
    p.add_argument("--docs", default="data/docs", help="folder with .txt/.md/.pdf files")
    p.add_argument("--index", default="index", help="folder where the index is stored")
    p.add_argument("--embedder", choices=["sbert", "lsa"], help="embedding model (default: sbert, or EMBEDDER env)")
    p.add_argument("--provider", choices=["extractive", "ollama", "openai"], help="answer generator (default: extractive, or LLM_PROVIDER env)")
    p.add_argument("--model", help="LLM model name for ollama/openai")
    p.add_argument("--k", type=int, default=4, help="number of chunks to retrieve")
    p.add_argument("--chunk-size", type=int, default=500)
    p.add_argument("--overlap", type=int, default=100)
    p.add_argument("--json", action="store_true", help="print the raw result as JSON")
    a = p.parse_args()

    rag = NaiveRAG(a.docs, a.index, get_embedder(a.embedder), a.chunk_size, a.overlap, a.k)
    if a.command == "index":
        print("Indexed:", rag.build_index())
    elif a.command == "ask":
        if not a.question:
            p.error("the 'ask' command needs a question")
        res = rag.answer(a.question, a.provider, a.model)
        print(json.dumps(res, indent=2)) if a.json else show(res)
    else:
        print("Type a question (or 'exit').")
        while True:
            q = input("\n> ").strip()
            if q.lower() in {"exit", "quit", ""}:
                break
            show(rag.answer(q, a.provider, a.model))


if __name__ == "__main__":
    try:
        main()
    except (ImportError, RuntimeError, FileNotFoundError, ValueError) as exc:
        sys.exit(f"Error: {exc}")
