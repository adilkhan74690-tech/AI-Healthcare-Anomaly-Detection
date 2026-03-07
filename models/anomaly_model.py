import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from collections import deque
import joblib

class AnomalyDetectionModel:
    def __init__(self, contamination=0.05):
        self.contamination = contamination
        self.scaler = StandardScaler()
        self.iso_forest = IsolationForest(contamination=contamination, random_state=42)
        self.lof = LocalOutlierFactor(contamination=contamination)
        self.is_fitted = False
        self.history = deque(maxlen=100)
        
    def fit(self, X):
        X_scaled = self.scaler.fit_transform(X)
        self.iso_forest.fit(X_scaled)
        self.lof.fit(X_scaled)
        self.is_fitted = True
        
    def predict(self, X):
        if not self.is_fitted:
            raise ValueError("Model not fitted yet")
        
        X_scaled = self.scaler.transform(X.reshape(1, -1))
        iso_score = self.iso_forest.decision_function(X_scaled)[0]
        lof_score = self.lof.negative_outlier_factor_[0] if hasattr(self.lof, 'negative_outlier_factor_') else 0
        
        iso_score = (iso_score + 1) / 2
        lof_score = (lof_score + 1) / 2
        
        temporal_score = self._compute_temporal_score(X)
        
        score = 0.5 * iso_score + 0.3 * lof_score + 0.2 * temporal_score
        self.history.append(score)
        
        return float(np.clip(score, 0, 1))
    
    def _compute_temporal_score(self, X):
        if len(self.history) < 2:
            return 0.0
        
        recent = list(self.history)[-10:]
        mean = np.mean(recent)
        std = np.std(recent) + 1e-6
        
        deviation = abs(X[0] - mean) / std
        score = min(deviation / 3, 1.0)
        
        return float(score)
    
    def save(self, path):
        joblib.dump(self, path)
    
    @staticmethod
    def load(path):
        return joblib.load(path)

def create_default_model(X=None):
    model = AnomalyDetectionModel()
    if X is not None:
        model.fit(X)
    return model
