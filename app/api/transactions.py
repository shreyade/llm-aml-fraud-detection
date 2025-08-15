from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Transaction
from typing import Optional
from datetime import datetime, timedelta

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.get("")
def list_transactions(
    db: Session = Depends(get_db),
    flagged: Optional[bool] = None,
    days: int = Query(default=30, ge=1, le=365)
):
    since = datetime.utcnow() - timedelta(days=days)
    q = db.query(Transaction).filter(Transaction.timestamp >= since)
    if flagged is not None:
        q = q.filter(Transaction.flagged == flagged)
    txs = q.order_by(Transaction.timestamp.desc()).limit(1000).all()
    return [to_dict(t) for t in txs]

def to_dict(t: Transaction):
    return {
        "id": t.id,
        "account_id": t.account_id,
        "timestamp": t.timestamp.isoformat(),
        "amount": t.amount,
        "currency": t.currency,
        "merchant": t.merchant,
        "merchant_category": t.merchant_category,
        "country": t.country,
        "direction": t.direction,
        "description": t.description,
        "anomaly_score": t.anomaly_score,
        "rule_score": t.rule_score,
        "similarity_score": t.similarity_score,
        "flagged": t.flagged,
    }
