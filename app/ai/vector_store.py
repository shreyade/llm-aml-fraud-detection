from typing import List, Tuple, Optional
import numpy as np
from sqlalchemy import create_engine
from app.config import VECTOR_BACKEND, PGVECTOR_URL
from app.ai.embeddings import embed_texts

class MemoryVectorStore:
    def __init__(self):
        self.ids: List[str] = []
        self.texts: List[str] = []
        self.vecs: Optional[np.ndarray] = None
    def add(self, ids: List[str], texts: List[str]):
        embs = embed_texts(texts)
        self.ids.extend(ids); self.texts.extend(texts)
        self.vecs = embs if self.vecs is None else np.vstack([self.vecs, embs])
    def search(self, query: str, k: int = 5) -> List[Tuple[str, str, float]]:
        if not self.texts:
            return []
        q = embed_texts([query])
        sims = (q / (np.linalg.norm(q, axis=1, keepdims=True)+1e-9)) @ (self.vecs.T / (np.linalg.norm(self.vecs, axis=1, keepdims=True)+1e-9))
        idx = np.argsort(-sims[0])[:k]
        return [(self.ids[i], self.texts[i], float(sims[0, i])) for i in idx]

class PgVectorStore:
    def __init__(self):
        if not PGVECTOR_URL:
            raise RuntimeError("PGVECTOR_URL not set")
        self.engine = create_engine(PGVECTOR_URL)
        with self.engine.begin() as conn:
            conn.exec_driver_sql("CREATE EXTENSION IF NOT EXISTS vector;")
            conn.exec_driver_sql("""CREATE TABLE IF NOT EXISTS tx_vectors(
                id TEXT PRIMARY KEY,
                text TEXT,
                embedding vector(384)
            );""")
            conn.exec_driver_sql("CREATE INDEX IF NOT EXISTS idx_tx_vectors_embedding ON tx_vectors USING ivfflat (embedding vector_cosine_ops);")
    def add(self, ids: List[str], texts: List[str]):
        embs = embed_texts(texts)
        with self.engine.begin() as conn:
            for i, t, v in zip(ids, texts, embs):
                conn.exec_driver_sql(
                    "INSERT INTO tx_vectors(id, text, embedding) VALUES (%s, %s, %s) ON CONFLICT (id) DO UPDATE SET text=EXCLUDED.text, embedding=EXCLUDED.embedding;",
                    (i, t, [float(x) for x in v])
                )
    def search(self, query: str, k: int = 5) -> List[Tuple[str, str, float]]:
        q = embed_texts([query])[0].astype(float).tolist()
        with self.engine.begin() as conn:
            rows = conn.exec_driver_sql(
                "SELECT id, text, 1 - (embedding <=> %s::vector) AS score FROM tx_vectors ORDER BY embedding <=> %s::vector LIMIT %s;",
                (q, q, k)
            ).fetchall()
        return [(r[0], r[1], float(r[2])) for r in rows]

def get_store():
    if VECTOR_BACKEND == "pgvector":
        return PgVectorStore()
    return MemoryVectorStore()
