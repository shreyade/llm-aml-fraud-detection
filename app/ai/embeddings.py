from typing import List
import numpy as np
from app.config import EMBEDDINGS_BACKEND

_model = None
_vectorizer = None

def _ensure_sentence_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def _ensure_tfidf():
    global _vectorizer
    if _vectorizer is None:
        from sklearn.feature_extraction.text import TfidfVectorizer
        _vectorizer = TfidfVectorizer(max_features=4096)
    return _vectorizer

def embed_texts(texts: List[str]) -> np.ndarray:
    if EMBEDDINGS_BACKEND == "sentence":
        model = _ensure_sentence_model()
        vecs = model.encode(texts, show_progress_bar=False, normalize_embeddings=True)
        return np.array(vecs, dtype=np.float32)
    else:
        vec = _ensure_tfidf()
        X = vec.fit_transform(texts)
        X = X / (np.linalg.norm(X.toarray(), axis=1, keepdims=True) + 1e-9)
        return X.toarray().astype("float32")

def cosine_sim(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a = a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)
    b = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-9)
    return a @ b.T
