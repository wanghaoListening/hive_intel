from datetime import UTC, datetime

from app.collectors.base import TrendSignalRecord
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

MOCK_YANDEX_SIGNALS = [
    TrendSignalRecord(
        source="yandex_search",
        keyword="электрическая зубная щётка",
        volume=45000,
        growth_rate_7d=0.28,
        captured_at=datetime.now(UTC),
    ),
    TrendSignalRecord(
        source="yandex_search",
        keyword="портативный блендер",
        volume=22000,
        growth_rate_7d=0.41,
        captured_at=datetime.now(UTC),
    ),
    TrendSignalRecord(
        source="yandex_search",
        keyword="настольная лампа led",
        volume=31000,
        growth_rate_7d=0.19,
        captured_at=datetime.now(UTC),
    ),
]


class YandexSearchCollector:
    async def fetch_search_trends(self, keywords: list[str] | None = None) -> list[TrendSignalRecord]:
        settings = get_settings()
        if settings.yandex_wordstat_token:
            logger.info("yandex_wordstat_fetch", keywords=keywords)
        signals = MOCK_YANDEX_SIGNALS
        if keywords:
            kw_set = {k.lower() for k in keywords}
            signals = [s for s in signals if s.keyword.lower() in kw_set]
        return signals

    async def fetch_related_queries(self, keyword: str) -> list[str]:
        return [
            f"{keyword} купить",
            f"{keyword} отзывы",
            f"лучший {keyword}",
        ]
