"""Embedding back-ends.

* ``sbert``  (default) - sentence-transformers, a real neural embedding model. Needs internet once to
  download the model (about 90 MB) and ``pip install sentence-transformers``.
* ``lsa``    - TF-IDF + truncated SVD (latent semantic analysis). Runs fully offline with scikit-learn only.
  It is a fallback for machines without internet or a GPU; retrieval quality is lower than sbert.
"""
import os

import numpy as np


class SBertEmbedder:
    name = "sbert"
    needs_fit = False

    def __init__(self, model_name=None):
        self.model_name = model_name or os.getenv("SBERT_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise ImportError("sentence-transformers is not installed. Run `pip install sentence-transformers` "
                                  "or use the offline fallback with `--embedder lsa`.") from exc
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def fit(self, texts):
        return self

    def encode(self, texts):
        vecs = self._load().encode(list(texts), normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
        return np.asarray(vecs, dtype="float32")


class LSAEmbedder:
    name = "lsa"
    needs_fit = True

    def __init__(self, n_components: int = 64):
        self.n_components = n_components
        self.vectorizer = None
        self.svd = None

    def fit(self, texts):
        from sklearn.decomposition import TruncatedSVD
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True, ngram_range=(1, 2))
        x = self.vectorizer.fit_transform(texts)
        n = max(2, min(self.n_components, x.shape[0] - 1, x.shape[1] - 1))
        self.svd = TruncatedSVD(n_components=n, random_state=42).fit(x)
        return self

    def encode(self, texts):
        z = self.svd.transform(self.vectorizer.transform(list(texts)))
        norms = np.linalg.norm(z, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return (z / norms).astype("float32")


def get_embedder(name=None):
    name = (name or os.getenv("EMBEDDER", "sbert")).lower()
    if name == "sbert":
        return SBertEmbedder()
    if name == "lsa":
        return LSAEmbedder()
    raise ValueError(f"Unknown embedder '{name}'. Use 'sbert' or 'lsa'.")
