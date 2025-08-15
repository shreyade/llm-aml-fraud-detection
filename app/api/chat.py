from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Transaction
from app.ai.vector_store import get_store
from app.config import OPENAI_API_KEY

router = APIRouter(prefix="/chat", tags=["chat"])

VECTOR_STORE = get_store()
WARMED = False

def _warm(db: Session):
    global WARMED
    if WARMED: return
    txs = db.query(Transaction).all()
    VECTOR_STORE.add(
        [str(t.id) for t in txs],
        [f"{t.description} merchant:{t.merchant} amount:{t.amount:.2f} mcc:{t.merchant_category} country:{t.country} dir:{t.direction}" for t in txs]
    )
    WARMED = True

@router.get("/qa")
def qa(query: str, db: Session = Depends(get_db)):
    _warm(db)
    ctx = VECTOR_STORE.search(query, k=8)
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            context_block = "\n".join([f"- (tx:{rid}) {txt} [sim={score:.2f}]" for rid, txt, score in ctx])
            prompt = f"You are a compliance analyst assistant. Using only the context below, answer the question briefly and precisely.\n\nContext:\n{context_block}\n\nQuestion: {query}\nAnswer:"
            resp = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "user", "content": prompt}], temperature=0.2)
            answer = resp.choices[0].message.content
            return {"answer": answer, "context": [{"id": rid, "score": score} for rid, _, score in ctx]}
        except Exception:
            pass
    summary = "Top related transactions: " + ", ".join([f"tx {rid} (score {score:.2f})" for rid, _, score in ctx])
    return {"answer": summary, "context": [{"id": rid, "score": score} for rid, _, score in ctx]}
