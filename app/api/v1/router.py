from fastapi import APIRouter

from app.api.v1 import auth, chat, jobs, marketplaces, products, recommendations, trends, webhooks

router = APIRouter(prefix="/v1")
router.include_router(products.router)
router.include_router(trends.router)
router.include_router(recommendations.router)
router.include_router(marketplaces.router)
router.include_router(jobs.router)
router.include_router(chat.router)
router.include_router(auth.router)
router.include_router(webhooks.router)
