"""A tiny in-memory vector store with cosine-similarity search and disk persistence."""
import json
from pathlib import Path

import numpy as np


class VectorStore:
    def __init__(self, embedder):
        self.embedder = embedder
        self.chunks = []
        self.matrix = None

    def build(self, chunks):
        self.chunks = list(chunks)
        texts = [c["text"] for c in self.chunks]
        if self.embedder.needs_fit:
            self.embedder.fit(texts)
        self.matrix = self.embedder.encode(texts)
        return self

    def search(self, query: str, k: int = 4):
        """Return the k most similar chunks as (chunk, cosine_score). Vectors are L2-normalised."""
        q = self.embedder.encode([query])[0]
        scores = self.matrix @ q
        order = np.argsort(-scores)[:k]
        return [(self.chunks[i], float(scores[i])) for i in order]

    def save(self, folder, fingerprint=""):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "chunks.json").write_text(json.dumps(self.chunks, ensure_ascii=False, indent=1), encoding="utf-8")
        np.save(folder / "embeddings.npy", self.matrix)
        (folder / "meta.json").write_text(json.dumps({"embedder": self.embedder.name, "n_chunks": len(self.chunks), "fingerprint": fingerprint}), encoding="utf-8")

    @classmethod
    def load(cls, folder, embedder, fingerprint=None):
        folder = Path(folder)
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        if fingerprint is not None and meta.get("fingerprint") != fingerprint:
            raise ValueError("Index is out of date (documents or chunk settings changed). Rebuilding.")
        if meta["embedder"] != embedder.name:
            raise ValueError(f"Index was built with '{meta['embedder']}' but '{embedder.name}' was requested. Re-run `index`.")
        store = cls(embedder)
        store.chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        if embedder.needs_fit:  # offline LSA is cheap to refit and must match the stored chunks
            embedder.fit([c["text"] for c in store.chunks])
            store.matrix = embedder.encode([c["text"] for c in store.chunks])
        else:
            store.matrix = np.load(folder / "embeddings.npy")
        return store

    @staticmethod
    def exists(folder):
        return (Path(folder) / "meta.json").exists()
