from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas import ProductResponse, ProductSearchParams
from app.services import ProductService

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/search", response_model=list[ProductResponse])
async def search_products(
    params: ProductSearchParams = Depends(),
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = ProductService(db)
    return await service.search(params)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    import uuid

    service = ProductService(db)
    product = await service.get_by_id(uuid.UUID(product_id))
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
