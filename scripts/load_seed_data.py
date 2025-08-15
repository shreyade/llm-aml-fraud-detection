import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import Base, engine, SessionLocal
from app.models import Transaction, FraudCase
from app.ai.embeddings import embed_texts

random.seed(42)

def generate_transactions(n=1500):
    merchants = ["Acme Securities", "Global Remit", "CoffeeBox", "Metro Grocery", "eTradeX", "SwiftPay", "Sunrise Hotel", "SuperMart"]
    mccs = ["6211", "4829", "5814", "5411", "6211", "4829", "7011", "5411"]
    countries = ["US", "US", "US", "US", "CA", "GB", "IR", "SY", "DE", "IN"]
    directions = ["DEBIT", "CREDIT", "TRANSFER_IN", "TRANSFER_OUT"]
    base = datetime.utcnow() - timedelta(days=45)
    rows = []
    for i in range(n):
        ts = base + timedelta(minutes=random.randint(0, 45*24*60))
        amt = round(random.uniform(5, 25000), 2)
        idx = random.randrange(len(merchants))
        rows.append({
            "account_id": f"ACCT-{random.randint(1000, 1100)}",
            "timestamp": ts,
            "amount": amt,
            "currency": "USD",
            "merchant": merchants[idx],
            "merchant_category": mccs[idx],
            "country": random.choice(countries),
            "direction": random.choice(directions),
            "description": f"Payment at {merchants[idx]} for services"
        })
    for acct in ["ACCT-1001", "ACCT-1002", "ACCT-1003"]:
        for _ in range(4):
            ts = datetime.utcnow() - timedelta(days=random.randint(1,5))
            rows.append({
                "account_id": acct,
                "timestamp": ts,
                "amount": 9900 + random.uniform(-50, 50),
                "currency": "USD",
                "merchant": "Global Remit",
                "merchant_category": "4829",
                "country": "US",
                "direction": "CREDIT",
                "description": "Cash deposit"
            })
    return rows

def insert_rows(rows):
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        for r in rows:
            db.add(Transaction(**r))
        db.commit()
        cases = [
            {"title": "Structuring deposits", "summary": "Multiple cash deposits around 9900 in short time"},
            {"title": "Money service transfers", "summary": "Repeated transfers to money service business"},
        ]
        vecs = embed_texts([c["summary"] for c in cases])
        for c, v in zip(cases, vecs):
            db.add(FraudCase(title=c["title"], summary=c["summary"], pattern_vector=v.tolist()))
        db.commit()
        print("Seed complete.")
    finally:
        db.close()

if __name__ == "__main__":
    rows = generate_transactions(1500)
    insert_rows(rows)
