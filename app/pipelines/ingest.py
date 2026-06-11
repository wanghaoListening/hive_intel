import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.collectors.base import RawProductRecord, TrendSignalRecord, trend_source_from_literal
from app.models import (
    CollectionJob,
    JobStatus,
    Product,
    ProductSnapshot,
    SearchTrend,
    TrendSignal,
)
from app.pipelines.normalizer import (
    compute_sales_velocity_proxy,
    normalize_product,
    quality_check,
)
from app.core.logging import get_logger

logger = get_logger(__name__)


async def ingest_products(session: AsyncSession, records: list[RawProductRecord]) -> int:
    count = 0
    for record in records:
        if not quality_check(record):
            continue
        data = normalize_product(record)
        result = await session.execute(
            select(Product).where(
                Product.platform == record.platform,
                Product.platform_product_id == record.platform_product_id,
            )
        )
        product = result.scalar_one_or_none()
        if product:
            for key, value in data.items():
                if value is not None and key not in ("platform", "platform_product_id"):
                    setattr(product, key, value)
        else:
            product = Product(**data)
            session.add(product)
            await session.flush()

        snapshot = ProductSnapshot(
            product_id=product.id,
            price_rub=record.price_rub,
            sales_rank=record.sales_rank,
            review_count=record.review_count,
            rating=record.rating,
            sales_velocity_proxy=compute_sales_velocity_proxy(record),
        )
        session.add(snapshot)
        count += 1
    await session.flush()
    logger.info("ingest_products_complete", count=count)
    return count


async def ingest_trend_signals(session: AsyncSession, signals: list[TrendSignalRecord]) -> int:
    count = 0
    for signal in signals:
        session.add(
            TrendSignal(
                source=trend_source_from_literal(signal.source),
                keyword=signal.keyword,
                volume=signal.volume,
                engagement=signal.engagement,
                growth_rate_7d=signal.growth_rate_7d,
                raw_payload=signal.raw_payload,
            )
        )
        if signal.source == "yandex_search" and signal.volume is not None:
            session.add(
                SearchTrend(
                    keyword=signal.keyword,
                    search_volume=signal.volume,
                    growth_rate_wow=signal.growth_rate_7d,
                )
            )
        count += 1
    await session.flush()
    return count


async def run_collection_job(
    session: AsyncSession,
    job_type: str,
    platform: str | None,
    func,
) -> CollectionJob:
    job = CollectionJob(job_type=job_type, platform=platform, status=JobStatus.RUNNING)
    session.add(job)
    await session.flush()
    try:
        records_count = await func(session)
        job.status = JobStatus.COMPLETED
        job.records_count = records_count
    except Exception as exc:
        job.status = JobStatus.FAILED
        job.error_message = str(exc)
        logger.exception("collection_job_failed", job_type=job_type)
        raise
    finally:
        from datetime import UTC, datetime

        job.finished_at = datetime.now(UTC)
        await session.flush()
    return job
