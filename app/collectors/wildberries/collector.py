from app.collectors.base import RawProductRecord, SearchQuery
from app.core.logging import get_logger
from app.models import Platform

logger = get_logger(__name__)

MOCK_WB_PRODUCTS = [
    RawProductRecord(
        platform=Platform.WILDBERRIES,
        platform_product_id="wb-2001",
        title="Silicone Kitchen Utensil Set",
        title_ru="Набор силиконовых кухонных принадлежностей",
        category_id="kitchen",
        price_rub=1590.0,
        price_cny=75.0,
        url="https://www.wildberries.ru/catalog/2001",
        sales_rank=32,
        review_count=2100,
        rating=4.9,
    ),
    RawProductRecord(
        platform=Platform.WILDBERRIES,
        platform_product_id="wb-2002",
        title="Electric Toothbrush",
        title_ru="Электрическая зубная щётка",
        category_id="home_health",
        price_rub=2190.0,
        price_cny=165.0,
        url="https://www.wildberries.ru/catalog/2002",
        sales_rank=67,
        review_count=980,
        rating=4.6,
    ),
]


class WildberriesCollector:
    platform = Platform.WILDBERRIES

    async def fetch_products(self, query: SearchQuery | None = None) -> list[RawProductRecord]:
        query = query or SearchQuery()
        products = MOCK_WB_PRODUCTS
        if query.keyword:
            kw = query.keyword.lower()
            products = [
                p
                for p in products
                if kw in p.title.lower() or (p.title_ru and kw in p.title_ru.lower())
            ]
        logger.info("wb_fetch_products", count=len(products))
        return products[: query.limit]
