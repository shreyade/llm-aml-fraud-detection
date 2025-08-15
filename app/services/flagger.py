from typing import Dict
import numpy as np
from sqlalchemy.orm import Session
from app.models import Transaction, FlagEvent, FraudCase
from app.ai.rules import BUILTIN_RULES
from app.ai.anomalies import AnomalyScorer
from app.ai.embeddings import embed_texts, cosine_sim

NUMERIC_FEATURES = lambda t: [t.amount]

def run_flagger(db: Session) -> Dict[str, int]:
    rule_hit_ids = set()
    for rule in BUILTIN_RULES:
        hits = rule.fn(db)
        for t in hits:
            t.rule_score = max(t.rule_score, rule.weight)
            rule_hit_ids.add(t.id)
            db.add(FlagEvent(transaction_id=t.id, reason=rule.name, details={"description": rule.description}))
    db.commit()

    txs = db.query(Transaction).all()
    if not txs:
        return {"flagged": 0}
    X = np.array([NUMERIC_FEATURES(t) for t in txs])
    scorer = AnomalyScorer()
    scorer.fit(X)
    scores = scorer.score(X)
    for t, s in zip(txs, scores):
        t.anomaly_score = float(s)

    cases = db.query(FraudCase).all()
    if cases:
        texts = [f"{t.description} merchant:{t.merchant} mcc:{t.merchant_category}" for t in txs]
        tx_vecs = embed_texts(texts)
        import numpy as np
        case_vecs = np.array([np.array(c.pattern_vector, dtype="float32") for c in cases])
        sims = cosine_sim(tx_vecs, case_vecs).max(axis=1)
        for t, s in zip(txs, sims):
            t.similarity_score = float(s)

    flagged = 0
    for t in txs:
        score = t.rule_score * 0.5 + t.anomaly_score * 0.3 + t.similarity_score * 0.2
        if score >= 0.55 or t.id in rule_hit_ids:
            t.flagged = True
            flagged += 1
        db.add(t)
    db.commit()
    return {"flagged": flagged, "total": len(txs)}
