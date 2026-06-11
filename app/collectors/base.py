from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

from app.models import Platform, TrendSource


@dataclass
class SearchQuery:
    keyword: str | None = None
    category_id: str | None = None
    limit: int = 50


@dataclass
class RawProductRecord:
    platform: Platform
    platform_product_id: str
    title: str
    title_ru: str | None = None
    category_id: str | None = None
    price_rub: float | None = None
    price_cny: float | None = None
    image_url: str | None = None
    sku: str | None = None
    url: str | None = None
    sales_rank: int | None = None
    review_count: int | None = None
    rating: float | None = None
    raw_data: dict[str, Any] = field(default_factory=dict)


@dataclass
class TrendSnapshot:
    category_id: str
    avg_trend_score: float
    product_count: int


@dataclass
class TrendSignalRecord:
    source: Literal["vk", "reddit", "yandex_search"]
    keyword: str
    volume: int | None = None
    engagement: int | None = None
    growth_rate_7d: float | None = None
    raw_payload: dict[str, Any] = field(default_factory=dict)
    captured_at: datetime | None = None


def trend_source_from_literal(source: str) -> TrendSource:
    return TrendSource(source)
