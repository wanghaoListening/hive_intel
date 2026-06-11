from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession

from app.collectors.ozon.collector import OzonCollector
from app.collectors.supply_1688.collector import Supply1688Collector
from app.collectors.trend_signals.reddit.collector import RedditCollector
from app.collectors.trend_signals.vk.collector import VKCollector
from app.collectors.trend_signals.yandex_search.collector import YandexSearchCollector
from app.collectors.wildberries.collector import WildberriesCollector
from app.collectors.yandex.collector import YandexMarketCollector
from app.core.config import get_settings
from app.core.database import async_session_factory
from app.core.logging import get_logger
from app.pipelines.ingest import ingest_products, ingest_trend_signals, run_collection_job
from app.services.recommender import RecommenderService

logger = get_logger(__name__)
scheduler = AsyncIOScheduler()


async def _with_session(coro):
    async with async_session_factory() as session:
        try:
            result = await coro(session)
            await session.commit()
            return result
        except Exception:
            await session.rollback()
            raise


async def sync_ozon_products(session: AsyncSession) -> int:
    collector = OzonCollector()
    records = await collector.fetch_products()
    return await ingest_products(session, records)


async def sync_wb_products(session: AsyncSession) -> int:
    collector = WildberriesCollector()
    records = await collector.fetch_products()
    return await ingest_products(session, records)


async def sync_yandex_market(session: AsyncSession) -> int:
    collector = YandexMarketCollector()
    records = await collector.fetch_products()
    return await ingest_products(session, records)


async def sync_yandex_search_trends(session: AsyncSession) -> int:
    collector = YandexSearchCollector()
    signals = await collector.fetch_search_trends()
    return await ingest_trend_signals(session, signals)


async def sync_vk_signals(session: AsyncSession) -> int:
    collector = VKCollector()
    signals = await collector.fetch_signals()
    return await ingest_trend_signals(session, signals)


async def sync_reddit_mentions(session: AsyncSession) -> int:
    collector = RedditCollector()
    signals = await collector.fetch_signals()
    return await ingest_trend_signals(session, signals)


async def compute_trend_scores(session: AsyncSession) -> int:
    service = RecommenderService(session)
    return await service.score_all_products()


async def generate_recommendations(session: AsyncSession) -> int:
    service = RecommenderService(session)
    from app.schemas import PlatformEnum, RecommendationRequest

    for platform in PlatformEnum:
        await service.get_recommendations(RecommendationRequest(target_platform=platform, top_n=20))
    return 3


JOB_REGISTRY = {
    "sync_ozon_products": sync_ozon_products,
    "sync_wb_products": sync_wb_products,
    "sync_yandex_market": sync_yandex_market,
    "sync_yandex_search_trends": sync_yandex_search_trends,
    "sync_vk_signals": sync_vk_signals,
    "sync_reddit_mentions": sync_reddit_mentions,
    "compute_trend_scores": compute_trend_scores,
    "generate_recommendations": generate_recommendations,
}


async def trigger_job(job_name: str) -> None:
    func = JOB_REGISTRY.get(job_name)
    if not func:
        logger.error("unknown_job", job=job_name)
        return

    async def _run(session: AsyncSession):
        return await run_collection_job(session, job_name, None, func)

    await _with_session(_run)
    logger.info("job_completed", job=job_name)


def setup_scheduler() -> None:
    settings = get_settings()
    if not settings.scheduler_enabled:
        return

    async def _job(fn):
        await _with_session(fn)

    scheduler.add_job(_job, "interval", hours=6, args=[sync_ozon_products], id="sync_ozon")
    scheduler.add_job(_job, "interval", hours=6, args=[sync_wb_products], id="sync_wb")
    scheduler.add_job(
        _job, "interval", hours=24, args=[sync_yandex_search_trends], id="sync_yandex_search"
    )
    scheduler.add_job(_job, "interval", hours=12, args=[sync_vk_signals], id="sync_vk")
    scheduler.add_job(_job, "interval", hours=12, args=[sync_reddit_mentions], id="sync_reddit")
    scheduler.add_job(_job, "interval", hours=24, args=[compute_trend_scores], id="compute_scores")
    scheduler.start()
    logger.info("scheduler_started")


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown()
