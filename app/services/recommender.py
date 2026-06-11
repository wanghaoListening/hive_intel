from datetime import UTC, datetime

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.analytics.features import extract_features
from app.analytics.predictor import HotProductPredictor
from app.analytics.scoring import compute_trend_score, get_signal_sources
from app.models import Platform, Product, TrendSignal
from app.schemas import PlatformEnum, RecommendationItem, RecommendationRequest, RecommendationResponse


class RecommenderService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.predictor = HotProductPredictor()

    async def _load_signals(self) -> list[TrendSignal]:
        result = await self.session.execute(
            select(TrendSignal).order_by(desc(TrendSignal.captured_at)).limit(500)
        )
        return list(result.scalars().all())

    async def score_all_products(self) -> int:
        signals = await self._load_signals()
        result = await self.session.execute(
            select(Product).options(selectinload(Product.snapshots))
        )
        products = result.scalars().all()
        count = 0
        for product in products:
            features = extract_features(product, signals)
            score, confidence, margin = compute_trend_score(product, features, signals)
            product.trend_score = score
            product.confidence = confidence
            product.margin_estimate = margin
            product.competition_level = "low" if score > 60 else "medium" if score > 40 else "high"
            count += 1
        await self.session.flush()
        return count

    async def get_recommendations(self, req: RecommendationRequest) -> RecommendationResponse:
        platform = Platform(req.target_platform.value)
        query = (
            select(Product)
            .where(Product.platform == platform)
            .options(selectinload(Product.snapshots))
            .order_by(desc(Product.trend_score))
            .limit(req.top_n * 3)
        )
        if req.category:
            pass  # filtered after fetch
        if req.budget_max_rub:
            query = query.where(Product.price_rub <= req.budget_max_rub)

        result = await self.session.execute(query)
        products = result.scalars().all()
        if req.category:
            products = [
                p
                for p in products
                if p.raw_data and p.raw_data.get("category_id") == req.category
            ]
        signals = await self._load_signals()

        items: list[RecommendationItem] = []
        for product in products:
            if product.trend_score is None:
                features = extract_features(product, signals)
                score, confidence, margin = compute_trend_score(product, features, signals)
            else:
                features = extract_features(product, signals)
                score = product.trend_score
                confidence = product.confidence or 0.5
                margin = product.margin_estimate

            prediction = self.predictor.predict(features, score)
            items.append(
                RecommendationItem(
                    product=product,  # type: ignore[arg-type]
                    trend_score=score,
                    confidence=confidence,
                    margin_estimate=margin,
                    signal_sources=get_signal_sources(features),
                    platform_fit=req.target_platform.value,
                )
            )

        items.sort(key=lambda x: x.trend_score, reverse=True)
        return RecommendationResponse(items=items[: req.top_n], generated_at=datetime.now(UTC))

    async def get_hot_products(
        self,
        platform: PlatformEnum,
        category: str | None = None,
        top_n: int = 10,
    ) -> RecommendationResponse:
        req = RecommendationRequest(
            target_platform=platform,
            category=category,
            top_n=top_n,
        )
        return await self.get_recommendations(req)
