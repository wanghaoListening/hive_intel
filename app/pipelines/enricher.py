"""Enrich products with supply cost from 1688."""

from app.collectors.supply_1688.collector import Supply1688Collector


async def enrich_with_supply_cost(title: str, price_cny: float | None) -> float | None:
    if price_cny is not None:
        return price_cny
    collector = Supply1688Collector()
    return await collector.enrich_product_cost(title)
