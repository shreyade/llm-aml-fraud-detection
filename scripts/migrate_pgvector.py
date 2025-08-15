from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.config import PGVECTOR_URL
from app.database import SessionLocal
from app.models import Transaction
from app.ai.embeddings import embed_texts

def ensure_schema(eng):
    with eng.begin() as conn:
        conn.exec_driver_sql("CREATE EXTENSION IF NOT EXISTS vector;")
        conn.exec_driver_sql("""CREATE TABLE IF NOT EXISTS tx_vectors(
            id TEXT PRIMARY KEY,
            text TEXT,
            embedding vector(384)
        );""")
        conn.exec_driver_sql("CREATE INDEX IF NOT EXISTS idx_tx_vectors_embedding ON tx_vectors USING ivfflat (embedding vector_cosine_ops);")

def backfill(eng):
    db: Session = SessionLocal()
    try:
        txs = db.query(Transaction).all()
        if not txs:
            print("No transactions found to backfill.")
            return
        ids = [str(t.id) for t in txs]
        texts = [f"{t.description} merchant:{t.merchant} amount:{t.amount:.2f} mcc:{t.merchant_category} country:{t.country} dir:{t.direction}" for t in txs]
        embs = embed_texts(texts)
        with eng.begin() as conn:
            for i, txt, emb in zip(ids, texts, embs):
                conn.exec_driver_sql(
                    "INSERT INTO tx_vectors(id, text, embedding) VALUES (%s, %s, %s) ON CONFLICT (id) DO UPDATE SET text=EXCLUDED.text, embedding=EXCLUDED.embedding;",
                    (i, txt, [float(x) for x in emb])
                )
        print(f"Backfilled {len(ids)} vectors into pgvector.")
    finally:
        db.close()

def main():
    if not PGVECTOR_URL:
        raise RuntimeError("PGVECTOR_URL is not set")
    eng = create_engine(PGVECTOR_URL)
    ensure_schema(eng)
    backfill(eng)

if __name__ == "__main__":
    main()
