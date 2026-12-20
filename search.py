import re
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

import storage

_model = None
store = {"chunks": [], "vectors": None, "bm25": None}

STOP = {"the", "a", "an", "of", "in", "on", "at", "to", "is", "are", "was", "were",
        "what", "which", "who", "how", "does", "do", "did", "and", "or", "for",
        "by", "with", "from", "that", "this", "it", "its", "as", "be", "than"}


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def _set(chunks, vectors):
    store["chunks"] = chunks
    store["vectors"] = vectors
    store["bm25"] = BM25Okapi([tokenize(c["text"]) for c in chunks])


def index(chunks, persist=True):
    texts = [c["text"] for c in chunks]
    vectors = get_model().encode(texts, normalize_embeddings=True)
    _set(chunks, vectors)
    if persist:
        storage.save(chunks, vectors)


def load_saved():
    """Restore the last indexed document from the database, if there is one."""
    chunks, vectors = storage.load()
    if chunks:
        _set(chunks, vectors)
    return len(chunks)


def _rank_vector(question):
    q = get_model().encode(question, normalize_embeddings=True)
    return list((store["vectors"] @ q).argsort()[::-1])


def _rank_bm25(question):
    scores = store["bm25"].get_scores(tokenize(question))
    return list(scores.argsort()[::-1])


def search(question, k=3, mode="hybrid"):
    if not store["chunks"]:
        return []
    if mode == "vector":
        best = _rank_vector(question)
    elif mode == "bm25":
        best = _rank_bm25(question)
    else:  # hybrid: reciprocal rank fusion of both rankings
        fused = {}
        for ranking in (_rank_vector(question), _rank_bm25(question)):
            for rank, i in enumerate(ranking):
                fused[i] = fused.get(i, 0) + 1 / (60 + rank)
        best = sorted(fused, key=fused.get, reverse=True)
    return [{**store["chunks"][i]} for i in best[:k]]