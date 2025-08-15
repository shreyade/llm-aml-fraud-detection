from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.ai.rules import parse_nl_rule

router = APIRouter(prefix="/compliance", tags=["compliance"])

@router.get("/nl-rule-check")
def nl_rule_check(text: str, db: Session = Depends(get_db)):
    rule = parse_nl_rule(text)
    hits = rule.fn(db)
    return {"rule": rule.name, "description": rule.description, "count": len(hits), "sample_ids": [t.id for t in hits[:10]]}
