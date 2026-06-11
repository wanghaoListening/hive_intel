from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas import (
    CategoryTrendResponse,
    KeywordTrendResponse,
    PlatformEnum,
    TrendSignalResponse,
    TrendSourceEnum,
)
from app.services import TrendService

router = APIRouter(prefix="/trends", tags=["trends"])


@router.get("/categories", response_model=list[CategoryTrendResponse])
async def category_trends(
    platform: PlatformEnum | None = None,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = TrendService(db)
    return await service.get_category_trends(platform)


@router.get("/keywords", response_model=list[KeywordTrendResponse])
async def keyword_trends(
    keyword: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = TrendService(db)
    return await service.get_keyword_trends(keyword, limit)


@router.get("/social", response_model=list[TrendSignalResponse])
async def social_trends(
    keyword: str | None = None,
    source: TrendSourceEnum | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = TrendService(db)
    return await service.get_social_signals(keyword, source, limit)


@router.get("/signals", response_model=list[TrendSignalResponse])
async def all_signals(
    keyword: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = TrendService(db)
    return await service.get_all_signals(keyword, limit)
