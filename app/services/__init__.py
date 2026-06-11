from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Platform, Product, SearchTrend, TrendSignal, TrendSource
from app.schemas import (
    CategoryTrendResponse,
    KeywordTrendResponse,
    PlatformEnum,
    ProductResponse,
    ProductSearchParams,
    TrendSignalResponse,
    TrendSourceEnum,
)


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def search(self, params: ProductSearchParams) -> list[ProductResponse]:
        query = select(Product).options(selectinload(Product.snapshots))
        if params.platform:
            query = query.where(Product.platform == Platform(params.platform.value))
        if params.q:
            pattern = f"%{params.q}%"
            query = query.where(or_(Product.title.ilike(pattern), Product.title_ru.ilike(pattern)))
        if params.min_trend_score:
            query = query.where(Product.trend_score >= params.min_trend_score)
        query = query.order_by(desc(Product.trend_score)).offset(params.offset).limit(params.limit)
        result = await self.session.execute(query)
        return [ProductResponse.model_validate(p) for p in result.scalars().all()]

    async def get_by_id(self, product_id) -> ProductResponse | None:
        result = await self.session.execute(
            select(Product)
            .where(Product.id == product_id)
            .options(selectinload(Product.snapshots))
        )
        product = result.scalar_one_or_none()
        return ProductResponse.model_validate(product) if product else None


class TrendService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_keyword_trends(self, keyword: str | None = None, limit: int = 20) -> list[KeywordTrendResponse]:
        query = select(SearchTrend).order_by(desc(SearchTrend.captured_at)).limit(limit)
        if keyword:
            query = query.where(SearchTrend.keyword.ilike(f"%{keyword}%"))
        result = await self.session.execute(query)
        return [KeywordTrendResponse.model_validate(r) for r in result.scalars().all()]

    async def get_social_signals(
        self, keyword: str | None = None, source: TrendSourceEnum | None = None, limit: int = 20
    ) -> list[TrendSignalResponse]:
        query = select(TrendSignal).where(
            TrendSignal.source.in_([TrendSource.VK, TrendSource.REDDIT])
        ).limit(limit)
        if keyword:
            query = query.where(TrendSignal.keyword.ilike(f"%{keyword}%"))
        if source:
            query = query.where(TrendSignal.source == source.value)
        query = query.order_by(desc(TrendSignal.captured_at))
        result = await self.session.execute(query)
        return [TrendSignalResponse.model_validate(r) for r in result.scalars().all()]

    async def get_all_signals(self, keyword: str | None = None, limit: int = 50) -> list[TrendSignalResponse]:
        query = select(TrendSignal).order_by(desc(TrendSignal.captured_at)).limit(limit)
        if keyword:
            query = query.where(TrendSignal.keyword.ilike(f"%{keyword}%"))
        result = await self.session.execute(query)
        return [TrendSignalResponse.model_validate(r) for r in result.scalars().all()]

    async def get_category_trends(self, platform: PlatformEnum | None = None) -> list[CategoryTrendResponse]:
        query = (
            select(
                Product.raw_data["category_id"].astext.label("category"),
                Product.platform,
                func.avg(Product.trend_score).label("avg_score"),
                func.count(Product.id).label("cnt"),
            )
            .where(Product.trend_score.isnot(None))
            .group_by(Product.raw_data["category_id"].astext, Product.platform)
        )
        if platform:
            query = query.where(Product.platform == Platform(platform.value))
        result = await self.session.execute(query)
        return [
            CategoryTrendResponse(
                category=row.category or "unknown",
                platform=PlatformEnum(row.platform.value) if row.platform else None,
                avg_trend_score=round(float(row.avg_score or 0), 2),
                product_count=row.cnt,
            )
            for row in result.all()
        ]


class MarketplaceService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def compare(self, keyword: str) -> dict:
        pattern = f"%{keyword}%"
        result = await self.session.execute(
            select(Product)
            .where(or_(Product.title.ilike(pattern), Product.title_ru.ilike(pattern)))
            .order_by(desc(Product.trend_score))
        )
        products = result.scalars().all()
        platforms: dict[str, dict] = {}
        for p in products:
            key = p.platform.value
            if key not in platforms:
                platforms[key] = {
                    "product_count": 0,
                    "avg_trend_score": 0.0,
                    "avg_price_rub": 0.0,
                    "top_product": None,
                }
            platforms[key]["product_count"] += 1
            platforms[key]["avg_trend_score"] += p.trend_score or 0
            platforms[key]["avg_price_rub"] += p.price_rub or 0
            if not platforms[key]["top_product"]:
                platforms[key]["top_product"] = p.title

        for key, data in platforms.items():
            cnt = data["product_count"]
            if cnt:
                data["avg_trend_score"] = round(data["avg_trend_score"] / cnt, 2)
                data["avg_price_rub"] = round(data["avg_price_rub"] / cnt, 2)
            data["competition_level"] = "high" if cnt > 5 else "medium" if cnt > 2 else "low"

        return {"keyword": keyword, "platforms": platforms}
