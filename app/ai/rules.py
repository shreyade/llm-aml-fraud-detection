from dataclasses import dataclass
from typing import List, Callable
import re
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import Transaction
from app.config import STRUCTURING_THRESHOLD, STRUCTURING_WINDOW_DAYS, HIGH_RISK_COUNTRIES, HIGH_RISK_MCC

@dataclass
class Rule:
    name: str
    description: str
    weight: float
    fn: Callable[[Session], List[Transaction]]

def rule_structuring(window_days: int = STRUCTURING_WINDOW_DAYS, threshold: float = STRUCTURING_THRESHOLD, count: int = 3) -> Rule:
    description = f"Deposits just under ${threshold} within {window_days} days, occurring at least {count} times."
    def fn(db: Session):
        window_start = datetime.utcnow() - timedelta(days=window_days)
        txs = db.query(Transaction).filter(Transaction.timestamp >= window_start).all()
        bucket = {}
        for t in txs:
            if t.direction in ("CREDIT", "TRANSFER_IN") and t.amount < threshold and t.amount >= threshold * 0.8:
                bucket.setdefault(t.account_id, []).append(t)
        hits = []
        for _, lst in bucket.items():
            if len(lst) >= count:
                hits.extend(lst)
        return hits
    return Rule(name="Structuring", description=description, weight=0.6, fn=fn)

def rule_high_risk_geo() -> Rule:
    def fn(db: Session):
        return db.query(Transaction).filter(Transaction.country.in_(list(HIGH_RISK_COUNTRIES))).all()
    return Rule(name="HighRiskGeo", description="Transactions involving designated high-risk countries", weight=0.3, fn=fn)

def rule_high_risk_mcc() -> Rule:
    def fn(db: Session):
        return db.query(Transaction).filter(Transaction.merchant_category.in_(list(HIGH_RISK_MCC))).all()
    return Rule(name="HighRiskMCC", description="Transactions in higher-risk merchant categories", weight=0.25, fn=fn)

BUILTIN_RULES = [rule_structuring(), rule_high_risk_geo(), rule_high_risk_mcc()]

def parse_nl_rule(text: str) -> Rule:
    amount = None
    days = 7
    count = 3
    m_amt = re.search(r"\$?(\d{3,})", text.replace(",", ""))
    if m_amt:
        amount = float(m_amt.group(1))
    m_days = re.search(r"(\d+)\s*day", text)
    if m_days:
        days = int(m_days.group(1))
    m_count = re.search(r"(\d+)\s*(?:times|occurrences|repeats?)", text)
    if m_count:
        count = int(m_count.group(1))

    if amount:
        def fn(db: Session):
            window_start = datetime.utcnow() - timedelta(days=days)
            return db.query(Transaction).filter(Transaction.timestamp >= window_start, Transaction.amount >= amount).all()
        return Rule(name=f"NLRule_{amount}_{days}_{count}", description=text, weight=0.4, fn=fn)
    return rule_structuring(window_days=days, threshold=STRUCTURING_THRESHOLD, count=count)
