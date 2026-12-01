"""The naive RAG pipeline: load -> chunk -> embed -> index -> retrieve -> generate."""
from .chunking import chunk_documents
from .embedders import get_embedder
from .llm import generate
from .loader import fingerprint, load_documents
from .vectorstore import VectorStore


class NaiveRAG:
    def __init__(self, docs_dir="data/docs", index_dir="index", embedder=None, chunk_size=500, overlap=100, k=4):
        self.docs_dir, self.index_dir = docs_dir, index_dir
        self.embedder = embedder if embedder is not None else get_embedder()
        self.chunk_size, self.overlap, self.k = chunk_size, overlap, k
        self.store = None

    # ---- indexing phase -------------------------------------------------
    def build_index(self, save=True):
        docs = load_documents(self.docs_dir)
        chunks = chunk_documents(docs, self.chunk_size, self.overlap)
        self.store = VectorStore(self.embedder).build(chunks)
        if save:
            self.store.save(self.index_dir, fingerprint(docs, self.chunk_size, self.overlap))
        return {"documents": len(docs), "chunks": len(chunks), "embedder": self.embedder.name}

    def load_or_build(self):
        if self.store is None:
            if VectorStore.exists(self.index_dir):
                try:
                    fp = fingerprint(load_documents(self.docs_dir), self.chunk_size, self.overlap)
                    self.store = VectorStore.load(self.index_dir, self.embedder, fp)
                    return
                except ValueError:
                    pass  # other embedder, or documents/settings changed: rebuild
            self.build_index()

    # ---- query phase ----------------------------------------------------
    def retrieve(self, question, k=None):
        self.load_or_build()
        hits = self.store.search(question, k or self.k)
        return [{"rank": i, "source": c["doc_id"], "chunk_id": c["chunk_id"], "score": s, "text": c["text"]} for i, (c, s) in enumerate(hits, 1)]

    def answer(self, question, provider=None, model=None, k=None):
        sources = self.retrieve(question, k)
        text = generate(question, sources, provider, model)
        return {"question": question, "answer": text, "sources": sources}
