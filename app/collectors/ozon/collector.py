"""Ozon product collector - MVP with mock data, extensible to Seller API."""

from app.collectors.base import RawProductRecord, SearchQuery
from app.core.logging import get_logger
from app.models import Platform

logger = get_logger(__name__)

MOCK_PRODUCTS = [
    RawProductRecord(
        platform=Platform.OZON,
        platform_product_id="ozon-1001",
        title="Electric Toothbrush Pro",
        title_ru="Электрическая зубная щётка Pro",
        category_id="home_health",
        price_rub=2490.0,
        price_cny=180.0,
        image_url="https://example.com/toothbrush.jpg",
        url="https://www.ozon.ru/product/1001",
        sales_rank=120,
        review_count=856,
        rating=4.7,
    ),
    RawProductRecord(
        platform=Platform.OZON,
        platform_product_id="ozon-1002",
        title="LED Desk Lamp",
        title_ru="Настольная LED лампа",
        category_id="home",
        price_rub=1890.0,
        price_cny=95.0,
        url="https://www.ozon.ru/product/1002",
        sales_rank=45,
        review_count=1240,
        rating=4.8,
    ),
    RawProductRecord(
        platform=Platform.OZON,
        platform_product_id="ozon-1003",
        title="Portable Blender",
        title_ru="Портативный блендер",
        category_id="kitchen",
        price_rub=3290.0,
        price_cny=220.0,
        url="https://www.ozon.ru/product/1003",
        sales_rank=88,
        review_count=432,
        rating=4.5,
    ),
]


class OzonCollector:
    platform = Platform.OZON

    async def fetch_products(self, query: SearchQuery | None = None) -> list[RawProductRecord]:
        query = query or SearchQuery()
        products = MOCK_PRODUCTS
        if query.keyword:
            kw = query.keyword.lower()
            products = [
                p
                for p in products
                if kw in p.title.lower() or (p.title_ru and kw in p.title_ru.lower())
            ]
        if query.category_id:
            products = [p for p in products if p.category_id == query.category_id]
        logger.info("ozon_fetch_products", count=len(products), keyword=query.keyword)
        return products[: query.limit]

    async def fetch_by_api(self, query: SearchQuery) -> list[RawProductRecord]:
        """Placeholder for Ozon Seller API integration."""
        return await self.fetch_products(query)
