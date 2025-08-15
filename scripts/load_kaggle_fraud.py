import argparse, pandas as pd
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import Base, engine, SessionLocal
from app.models import Transaction

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="Path to Kaggle CSV file")
    ap.add_argument("--account-col", default=None)
    ap.add_argument("--amount-col", default="Amount")
    ap.add_argument("--timestamp-col", default=None)
    ap.add_argument("--country-col", default=None)
    ap.add_argument("--direction-col", default=None)
    ap.add_argument("--desc-col", default=None)
    ap.add_argument("--merchant-col", default=None)
    ap.add_argument("--mcc-col", default=None)
    ap.add_argument("--currency", default="USD")
    return ap.parse_args()

def main():
    args = parse_args()
    Base.metadata.create_all(bind=engine)
    df = pd.read_csv(args.csv)
    anchor = datetime.utcnow() - timedelta(days=7)
    def ts_from_row(r):
        if args.timestamp_col and args.timestamp_col in r and not pd.isna(r[args.timestamp_col]):
            v = r[args.timestamp_col]
            try:
                return pd.to_datetime(v)
            except:
                pass
        if "Time" in r:
            try:
                return anchor + timedelta(seconds=float(r["Time"]))
            except:
                return datetime.utcnow()
        return datetime.utcnow()
    rows = []
    for _, r in df.iterrows():
        amt = float(r[args.amount_col]) if args.amount_col in r and pd.notna(r[args.amount_col]) else 0.0
        tx = Transaction(
            account_id=str(r.get(args.account_col, "KAGGLE-ACCT")),
            timestamp=ts_from_row(r),
            amount=amt,
            currency=args.currency,
            merchant=str(r.get(args.merchant_col, "KaggleMerchant")),
            merchant_category=str(r.get(args.mcc_col, "0000")),
            country=str(r.get(args.country_col, "US")),
            direction=str(r.get(args.direction_col, "DEBIT")),
            description=str(r.get(args.desc_col, "Imported from Kaggle CSV"))
        )
        rows.append(tx)
    db: Session = SessionLocal()
    try:
        for tx in rows:
            db.add(tx)
        db.commit()
        print(f"Inserted {len(rows)} Kaggle transactions.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
