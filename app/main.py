from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import Transaction, FlagEvent, FraudCase
from app.api.transactions import router as tx_router
from app.api.search import router as search_router
from app.api.compliance import router as comp_router
from app.api.chat import router as chat_router
from app.services.flagger import run_flagger

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FinGuard AI", version="0.1.0")

app.include_router(tx_router)
app.include_router(search_router)
app.include_router(comp_router)
app.include_router(chat_router)

@app.post("/flag/run")
def run_flags(db: Session = Depends(get_db)):
    return run_flagger(db)
