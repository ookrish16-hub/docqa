from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
store = {"chunks": [], "vectors": None}

def index(chunks):
    texts = [c["text"] for c in chunks]
    store["vectors"] = model.encode(texts, normalize_embeddings=True)
    store["chunks"] = chunks

def search(question, k=3):
    if not store["chunks"]:
        return []
    q = model.encode(question, normalize_embeddings=True)
    scores = store["vectors"] @ q
    best = scores.argsort()[::-1][:k]
    return [{**store["chunks"][i], "score": float(scores[i])} for i in best]