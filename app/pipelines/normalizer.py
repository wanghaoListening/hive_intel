from app.collectors.base import RawProductRecord
from app.models import Product


def normalize_product(record: RawProductRecord) -> dict:
    return {
        "platform": record.platform,
        "platform_product_id": record.platform_product_id,
        "title": record.title,
        "title_ru": record.title_ru,
        "price_rub": record.price_rub,
        "price_cny": record.price_cny,
        "image_url": record.image_url,
        "sku": record.sku,
        "url": record.url,
        "raw_data": {**record.raw_data, "category_id": record.category_id},
    }


def quality_check(record: RawProductRecord) -> bool:
    if not record.title or not record.platform_product_id:
        return False
    if record.price_rub is not None and record.price_rub <= 0:
        return False
    return True


def compute_sales_velocity_proxy(record: RawProductRecord) -> float | None:
    if record.sales_rank is None:
        return None
    return max(0.0, 1000.0 / max(record.sales_rank, 1))


def upsert_product_fields(existing: Product | None, data: dict) -> dict:
    if existing:
        for key, value in data.items():
            if value is not None and key not in ("platform", "platform_product_id"):
                setattr(existing, key, value)
        return {}
    return data
