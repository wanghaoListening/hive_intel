"""Phase 4 SaaS: user auth, API keys, webhooks."""

import hashlib
import secrets
from datetime import UTC, datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    api_key_prefix: str
    created_at: datetime


class WebhookConfig(BaseModel):
    url: str
    events: list[str] = ["hot_product_detected"]


def generate_api_key() -> tuple[str, str]:
    """Returns (full_key, prefix) for storage."""
    key = f"hi_{secrets.token_urlsafe(32)}"
    prefix = key[:8]
    return key, prefix


def hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


async def notify_webhook(config: WebhookConfig, payload: dict) -> bool:
    """Send webhook notification stub."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(config.url, json={"event": payload, "sent_at": datetime.now(UTC).isoformat()})
            return resp.status_code < 400
    except Exception:
        return False
