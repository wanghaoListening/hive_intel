from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.services import MarketplaceService

router = APIRouter(prefix="/marketplaces", tags=["marketplaces"])


@router.get("/compare")
async def compare_marketplaces(
    keyword: str = Query(..., min_length=1),
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = MarketplaceService(db)
    return await service.compare(keyword)
