import numpy as np
from app.ai.anomalies import AnomalyScorer

def test_anomaly_scorer():
    X = np.random.randn(100,1)
    s = AnomalyScorer()
    s.fit(X)
    scores = s.score(X)
    assert scores.shape[0] == 100
