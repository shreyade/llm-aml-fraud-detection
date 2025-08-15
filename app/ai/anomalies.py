import numpy as np
from sklearn.ensemble import IsolationForest

class AnomalyScorer:
    def __init__(self, **kwargs):
        self.model = IsolationForest(n_estimators=150, contamination="auto", random_state=42, **kwargs)
        self.is_fit = False

    def fit(self, X: np.ndarray):
        self.model.fit(X)
        self.is_fit = True

    def score(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fit:
            raise RuntimeError("AnomalyScorer not fit yet")
        raw = self.model.decision_function(X)
        return (-raw - raw.min()) / (raw.max() - raw.min() + 1e-9)
