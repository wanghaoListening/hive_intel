from app.collectors.base import RawProductRecord, SearchQuery
from app.models import Platform

MOCK_YM_PRODUCTS = [
    RawProductRecord(
        platform=Platform.YANDEX_MARKET,
        platform_product_id="ym-3001",
        title="Smart Watch Band",
        title_ru="Ремешок для умных часов",
        category_id="electronics",
        price_rub=990.0,
        price_cny=45.0,
        url="https://market.yandex.ru/product/3001",
        sales_rank=150,
        review_count=320,
        rating=4.4,
    ),
]


class YandexMarketCollector:
    platform = Platform.YANDEX_MARKET

    async def fetch_products(self, query: SearchQuery | None = None) -> list[RawProductRecord]:
        query = query or SearchQuery()
        products = MOCK_YM_PRODUCTS
        if query.keyword:
            kw = query.keyword.lower()
            products = [
                p
                for p in products
                if kw in p.title.lower() or (p.title_ru and kw in p.title_ru.lower())
            ]
        return products[: query.limit]
