"""Seed mock data for local development."""

import asyncio

from app.collectors.ozon.collector import OzonCollector
from app.collectors.trend_signals.vk.collector import VKCollector
from app.collectors.trend_signals.yandex_search.collector import YandexSearchCollector
from app.collectors.wildberries.collector import WildberriesCollector
from app.collectors.yandex.collector import YandexMarketCollector
from app.core.database import async_session_factory, engine
from app.core.database import Base
from app.pipelines.ingest import ingest_products, ingest_trend_signals
from app.services.recommender import RecommenderService


async def seed() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        ozon = OzonCollector()
        wb = WildberriesCollector()
        ym = YandexMarketCollector()
        yandex_search = YandexSearchCollector()
        vk = VKCollector()

        await ingest_products(session, await ozon.fetch_products())
        await ingest_products(session, await wb.fetch_products())
        await ingest_products(session, await ym.fetch_products())
        await ingest_trend_signals(session, await yandex_search.fetch_search_trends())
        await ingest_trend_signals(session, await vk.fetch_signals())

        recommender = RecommenderService(session)
        await recommender.score_all_products()
        await session.commit()
        print("Seed data loaded successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
