from app.collectors.base import RawProductRecord, SearchQuery


class Supply1688Collector:
    """1688 supply-side cost data collector stub."""

    async def fetch_supply_prices(self, keyword: str) -> list[dict]:
        return [
            {"keyword": keyword, "price_cny": 85.0, "moq": 10, "supplier": "mock-supplier-1"},
            {"keyword": keyword, "price_cny": 92.0, "moq": 5, "supplier": "mock-supplier-2"},
        ]

    async def enrich_product_cost(self, title: str) -> float | None:
        records = await self.fetch_supply_prices(title)
        if records:
            return min(r["price_cny"] for r in records)
        return None
