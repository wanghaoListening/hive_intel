from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas import RecommendationRequest, RecommendationResponse
from app.services.recommender import RecommenderService

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("", response_model=RecommendationResponse)
async def get_recommendations(
    req: RecommendationRequest,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    service = RecommenderService(db)
    return await service.get_recommendations(req)
