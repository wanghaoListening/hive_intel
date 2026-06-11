import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import PlatformEnum, ProductSearchParams, RecommendationRequest
from app.services import MarketplaceService, ProductService, TrendService
from app.services.recommender import RecommenderService


class ToolExecutor:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.product_service = ProductService(session)
        self.trend_service = TrendService(session)
        self.recommender = RecommenderService(session)
        self.marketplace_service = MarketplaceService(session)

    async def execute(self, name: str, arguments: dict[str, Any]) -> str:
        handler = getattr(self, f"_tool_{name}", None)
        if not handler:
            return json.dumps({"error": f"Unknown tool: {name}"}, ensure_ascii=False)
        result = await handler(**arguments)
        return json.dumps(result, ensure_ascii=False, default=str)

    async def _tool_get_hot_products(
        self, platform: str, category: str | None = None, top_n: int = 10
    ) -> dict:
        resp = await self.recommender.get_hot_products(
            PlatformEnum(platform), category=category, top_n=top_n
        )
        return {"items": [i.model_dump() for i in resp.items], "generated_at": str(resp.generated_at)}

    async def _tool_get_category_trends(self, platform: str | None = None) -> dict:
        plat = PlatformEnum(platform) if platform else None
        trends = await self.trend_service.get_category_trends(plat)
        return {"categories": [t.model_dump() for t in trends]}

    async def _tool_get_keyword_trends(self, keyword: str) -> dict:
        trends = await self.trend_service.get_keyword_trends(keyword)
        return {"keywords": [t.model_dump() for t in trends]}

    async def _tool_get_social_signals(
        self, keyword: str | None = None, source: str | None = None
    ) -> dict:
        from app.schemas import TrendSourceEnum

        src = TrendSourceEnum(source) if source else None
        signals = await self.trend_service.get_social_signals(keyword, src)
        return {"signals": [s.model_dump() for s in signals]}

    async def _tool_get_recommendations(
        self,
        platform: str,
        category: str | None = None,
        budget_max_rub: float | None = None,
        top_n: int = 5,
    ) -> dict:
        req = RecommendationRequest(
            target_platform=PlatformEnum(platform),
            category=category,
            budget_max_rub=budget_max_rub,
            top_n=top_n,
        )
        resp = await self.recommender.get_recommendations(req)
        return {"items": [i.model_dump() for i in resp.items]}

    async def _tool_compare_marketplaces(self, keyword: str) -> dict:
        return await self.marketplace_service.compare(keyword)

    async def _tool_get_product_detail(self, product_id: str) -> dict:
        import uuid

        product = await self.product_service.get_by_id(uuid.UUID(product_id))
        return {"product": product.model_dump() if product else None}

    async def _tool_search_products(
        self, q: str, platform: str | None = None, limit: int = 10
    ) -> dict:
        params = ProductSearchParams(
            q=q,
            platform=PlatformEnum(platform) if platform else None,
            limit=limit,
        )
        products = await self.product_service.search(params)
        return {"products": [p.model_dump() for p in products]}
