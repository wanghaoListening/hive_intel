"""ML predictor stub - LightGBM integration for Phase 3."""

from dataclasses import dataclass

import numpy as np

from app.analytics.features import ProductFeatures


@dataclass
class PredictionResult:
    is_hot: bool
    probability: float
    model_version: str = "rule-engine-v1"


class HotProductPredictor:
    """MVP uses rule-based fallback; trains LightGBM when sufficient data exists."""

    def __init__(self, model_version: str = "rule-engine-v1"):
        self.model_version = model_version
        self._model = None

    def predict(self, features: ProductFeatures, trend_score: float) -> PredictionResult:
        if self._model is not None:
            X = np.array([[features.yandex_growth, features.vk_engagement_growth, trend_score]])
            prob = float(self._model.predict(X)[0])
            return PredictionResult(is_hot=prob > 0.6, probability=prob, model_version=self.model_version)

        prob = min(1.0, trend_score / 100.0)
        return PredictionResult(is_hot=trend_score >= 55.0, probability=prob, model_version=self.model_version)

    def train(self, X: np.ndarray, y: np.ndarray) -> None:
        try:
            import lightgbm as lgb

            self._model = lgb.LGBMClassifier(n_estimators=50, max_depth=4)
            self._model.fit(X, y)
            self.model_version = "lightgbm-v1"
        except Exception:
            self._model = None
