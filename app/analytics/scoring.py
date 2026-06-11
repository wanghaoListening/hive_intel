from app.analytics.features import (
    DEFAULT_WEIGHTS,
    ProductFeatures,
    compute_confidence,
    compute_margin_potential,
    normalize_score,
)
from app.models import Product, TrendSignal


def compute_trend_score(
    product: Product,
    features: ProductFeatures,
    signals: list[TrendSignal],
    weights: dict[str, float] | None = None,
) -> tuple[float, float, float | None]:
    w = weights or DEFAULT_WEIGHTS

    margin = compute_margin_potential(product.price_rub, product.price_cny)
    competitor_inverse = 1.0 - features.competitor_density
    seasonality = 0.5  # placeholder until historical data available

    score = (
        w["yandex_search_growth"] * normalize_score(features.yandex_growth)
        + w["vk_engagement_growth"] * normalize_score(features.vk_engagement_growth)
        + w["reddit_mention_growth"] * normalize_score(features.reddit_mention_growth)
        + w["sales_velocity_change"] * normalize_score(features.sales_velocity / 10.0)
        + w["competitor_density_inverse"] * competitor_inverse
        + w["margin_potential"] * margin
        + w["seasonality_factor"] * seasonality
    )
    confidence = compute_confidence(features)
    return round(score * 100, 2), confidence, margin * 100 if margin else None


def get_signal_sources(features: ProductFeatures) -> list[str]:
    sources = []
    if features.yandex_growth > 0:
        sources.append("yandex_search")
    if features.vk_engagement_growth > 0:
        sources.append("vk")
    if features.reddit_mention_growth > 0:
        sources.append("reddit")
    if features.sales_velocity > 0:
        sources.append("marketplace")
    return sources
