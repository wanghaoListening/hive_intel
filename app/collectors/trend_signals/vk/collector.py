from datetime import UTC, datetime

from app.collectors.base import TrendSignalRecord
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

MOCK_VK_SIGNALS = [
    TrendSignalRecord(
        source="vk",
        keyword="электрическая зубная щётка",
        volume=1250,
        engagement=8430,
        growth_rate_7d=0.34,
        captured_at=datetime.now(UTC),
    ),
    TrendSignalRecord(
        source="vk",
        keyword="настольная лампа",
        volume=890,
        engagement=5210,
        growth_rate_7d=0.22,
        captured_at=datetime.now(UTC),
    ),
]


class VKCollector:
    async def fetch_signals(self, keywords: list[str] | None = None) -> list[TrendSignalRecord]:
        settings = get_settings()
        if settings.vk_access_token:
            logger.info("vk_api_fetch", keywords=keywords)
            # Real VK API: wall.search, newsfeed.search
        signals = MOCK_VK_SIGNALS
        if keywords:
            kw_set = {k.lower() for k in keywords}
            signals = [s for s in signals if s.keyword.lower() in kw_set]
        return signals

    async def fetch_hashtag_trends(self) -> list[TrendSignalRecord]:
        return await self.fetch_signals()
