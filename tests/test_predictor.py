import pytest

from app.analytics.predictor import HotProductPredictor
from app.analytics.features import ProductFeatures


def test_hot_product_predictor():
    predictor = HotProductPredictor()
    features = ProductFeatures(yandex_growth=0.3, sales_velocity=5.0)
    result = predictor.predict(features, trend_score=65.0)
    assert result.is_hot is True
    assert result.probability > 0.5
