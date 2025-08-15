from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Transaction
from app.ai.vector_store import get_store

router = APIRouter(prefix="/search", tags=["search"])

VECTOR_STORE = get_store()
WARMED = False

@router.get("")
def search(q: str, db: Session = Depends(get_db), k: int = 10):
    global WARMED
    if not WARMED:
        txs = db.query(Transaction).all()
        ids = [str(t.id) for t in txs]
        texts = [f"{t.description} merchant:{t.merchant} amount:{t.amount:.2f} mcc:{t.merchant_category} country:{t.country} dir:{t.direction}" for t in txs]
        VECTOR_STORE.add(ids, texts)
        WARMED = True
    results = VECTOR_STORE.search(q, k=k)
    return [{"id": rid, "text": txt, "score": score} for rid, txt, score in results]
