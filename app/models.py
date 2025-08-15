from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    amount = Column(Float)
    currency = Column(String, default="USD")
    merchant = Column(String)
    merchant_category = Column(String)  # MCC
    country = Column(String)
    direction = Column(String)  # DEBIT | CREDIT | TRANSFER_IN | TRANSFER_OUT
    description = Column(String)

    anomaly_score = Column(Float, default=0.0)
    rule_score = Column(Float, default=0.0)
    similarity_score = Column(Float, default=0.0)
    flagged = Column(Boolean, default=False)

class FraudCase(Base):
    __tablename__ = "fraud_cases"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    summary = Column(String)
    pattern_vector = Column(JSON)  # embedding as list[float]

class FlagEvent(Base):
    __tablename__ = "flag_events"
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"))
    reason = Column(String)
    details = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    transaction = relationship("Transaction")
