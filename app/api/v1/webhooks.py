from fastapi import APIRouter, Depends
from pydantic import BaseModel, HttpUrl

from app.core.security import verify_api_key
from app.services.auth import WebhookConfig, notify_webhook

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


class WebhookRequest(BaseModel):
    url: HttpUrl
    events: list[str] = ["hot_product_detected"]


@router.post("/register")
async def register_webhook(
    req: WebhookRequest,
    _: str = Depends(verify_api_key),
):
    config = WebhookConfig(url=str(req.url), events=req.events)
    ok = await notify_webhook(config, {"type": "test", "message": "Webhook registered"})
    return {"status": "registered" if ok else "failed", "url": str(req.url)}
