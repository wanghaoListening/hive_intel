from dataclasses import dataclass

from app.models import Product, TrendSignal


@dataclass
class ProductFeatures:
    sales_velocity: float = 0.0
    yandex_growth: float = 0.0
    vk_engagement_growth: float = 0.0
    reddit_mention_growth: float = 0.0
    review_count: int = 0
    competitor_density: float = 0.5


DEFAULT_WEIGHTS = {
    "yandex_search_growth": 0.25,
    "vk_engagement_growth": 0.15,
    "reddit_mention_growth": 0.10,
    "sales_velocity_change": 0.25,
    "competitor_density_inverse": 0.10,
    "margin_potential": 0.10,
    "seasonality_factor": 0.05,
}


def extract_features(
    product: Product,
    signals: list[TrendSignal],
    supply_cost_cny: float | None = None,
) -> ProductFeatures:
    title_key = (product.title_ru or product.title).lower()
    yandex_growth = 0.0
    vk_growth = 0.0
    reddit_growth = 0.0

    for signal in signals:
        if signal.keyword.lower() not in title_key and title_key not in signal.keyword.lower():
            continue
        if signal.source.value == "yandex_search":
            yandex_growth = max(yandex_growth, signal.growth_rate_7d or 0.0)
        elif signal.source.value == "vk":
            vk_growth = max(vk_growth, signal.growth_rate_7d or 0.0)
        elif signal.source.value == "reddit":
            reddit_growth = max(reddit_growth, signal.growth_rate_7d or 0.0)

    sales_velocity = 0.0
    if product.snapshots:
        latest = max(product.snapshots, key=lambda s: s.captured_at)
        sales_velocity = latest.sales_velocity_proxy or 0.0

    return ProductFeatures(
        sales_velocity=sales_velocity,
        yandex_growth=yandex_growth,
        vk_engagement_growth=vk_growth,
        reddit_mention_growth=reddit_growth,
        review_count=product.snapshots[-1].review_count if product.snapshots else 0,
    )


def compute_margin_potential(price_rub: float | None, price_cny: float | None) -> float:
    if not price_rub or not price_cny:
        return 0.0
    cost_rub = price_cny * 12.5  # approximate CNY/RUB
    margin = (price_rub - cost_rub - price_rub * 0.15) / price_rub
    return max(0.0, min(1.0, margin))


def compute_confidence(features: ProductFeatures) -> float:
    sources = sum(
        1
        for v in [features.yandex_growth, features.vk_engagement_growth, features.reddit_mention_growth]
        if v > 0
    )
    return min(1.0, 0.3 + sources * 0.23)


def normalize_score(value: float, cap: float = 1.0) -> float:
    return min(cap, max(0.0, value))
