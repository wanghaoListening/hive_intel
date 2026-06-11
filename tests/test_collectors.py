import pytest

from app.analytics.features import extract_features, compute_margin_potential
from app.analytics.scoring import compute_trend_score
from app.collectors.ozon.collector import OzonCollector
from app.collectors.trend_signals.yandex_search.collector import YandexSearchCollector
from app.models import Platform, Product, TrendSignal, TrendSource


@pytest.mark.asyncio
async def test_ozon_collector_returns_products():
    collector = OzonCollector()
    products = await collector.fetch_products()
    assert len(products) >= 1
    assert products[0].platform == Platform.OZON


@pytest.mark.asyncio
async def test_yandex_search_collector():
    collector = YandexSearchCollector()
    signals = await collector.fetch_search_trends()
    assert len(signals) >= 1
    assert signals[0].source == "yandex_search"


def test_trend_score_computation():
    product = Product(
        platform=Platform.OZON,
        platform_product_id="test-1",
        title="Test Product",
        title_ru="Тест",
        price_rub=2000.0,
        price_cny=150.0,
    )
    signals = [
        TrendSignal(source=TrendSource.YANDEX_SEARCH, keyword="тест", growth_rate_7d=0.3),
        TrendSignal(source=TrendSource.VK, keyword="тест", growth_rate_7d=0.2),
    ]
    features = extract_features(product, signals)
    score, confidence, margin = compute_trend_score(product, features, signals)
    assert score > 0
    assert 0 <= confidence <= 1
    assert margin is not None


def test_margin_potential():
    margin = compute_margin_potential(2000.0, 100.0)
    assert 0 <= margin <= 1
