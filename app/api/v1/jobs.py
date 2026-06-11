from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.jobs.scheduler import trigger_job

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/trigger/{job_name}")
async def trigger_collection_job(
    job_name: str,
    background_tasks: BackgroundTasks,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    valid_jobs = {
        "sync_ozon_products",
        "sync_wb_products",
        "sync_yandex_market",
        "sync_yandex_search_trends",
        "sync_vk_signals",
        "sync_reddit_mentions",
        "compute_trend_scores",
        "generate_recommendations",
    }
    if job_name not in valid_jobs:
        return {"error": f"Unknown job: {job_name}", "valid_jobs": list(valid_jobs)}
    background_tasks.add_task(trigger_job, job_name)
    return {"status": "triggered", "job": job_name}
