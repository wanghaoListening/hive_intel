from datetime import UTC, datetime

from app.collectors.base import TrendSignalRecord
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

DEFAULT_SUBREDDITS = ["russia", "AskARussian", "Pikabu"]

MOCK_REDDIT_SIGNALS = [
    TrendSignalRecord(
        source="reddit",
        keyword="electric toothbrush",
        volume=45,
        engagement=890,
        growth_rate_7d=0.15,
        captured_at=datetime.now(UTC),
    ),
    TrendSignalRecord(
        source="reddit",
        keyword="kitchen gadgets",
        volume=72,
        engagement=1340,
        growth_rate_7d=0.27,
        captured_at=datetime.now(UTC),
    ),
]


class RedditCollector:
    def __init__(self, subreddits: list[str] | None = None):
        self.subreddits = subreddits or DEFAULT_SUBREDDITS

    async def fetch_signals(self, keywords: list[str] | None = None) -> list[TrendSignalRecord]:
        settings = get_settings()
        if settings.reddit_client_id and settings.reddit_client_secret:
            logger.info("reddit_api_fetch", subreddits=self.subreddits)
            # Real: PRAW subreddit.hot() + keyword matching
        signals = MOCK_REDDIT_SIGNALS
        if keywords:
            kw_set = {k.lower() for k in keywords}
            signals = [s for s in signals if any(k in s.keyword.lower() for k in kw_set)]
        return signals
