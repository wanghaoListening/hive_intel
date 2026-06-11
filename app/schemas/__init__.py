import enum
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PlatformEnum(str, enum.Enum):
    OZON = "ozon"
    WILDBERRIES = "wildberries"
    YANDEX_MARKET = "yandex_market"


class TrendSourceEnum(str, enum.Enum):
    VK = "vk"
    REDDIT = "reddit"
    YANDEX_SEARCH = "yandex_search"


class HealthResponse(BaseModel):
    status: str
    version: str


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    platform: PlatformEnum
    platform_product_id: str
    title: str
    title_ru: str | None = None
    price_rub: float | None = None
    price_cny: float | None = None
    image_url: str | None = None
    trend_score: float | None = None
    confidence: float | None = None
    margin_estimate: float | None = None
    competition_level: str | None = None
    url: str | None = None


class ProductSearchParams(BaseModel):
    q: str | None = None
    platform: PlatformEnum | None = None
    category: str | None = None
    min_trend_score: float | None = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class TrendSignalResponse(BaseModel):
    source: TrendSourceEnum
    keyword: str
    volume: int | None = None
    engagement: int | None = None
    growth_rate_7d: float | None = None
    captured_at: datetime | None = None


class KeywordTrendResponse(BaseModel):
    keyword: str
    search_volume: int | None = None
    growth_rate_wow: float | None = None
    growth_rate_mom: float | None = None


class CategoryTrendResponse(BaseModel):
    category: str
    platform: PlatformEnum | None = None
    avg_trend_score: float
    product_count: int


class RecommendationRequest(BaseModel):
    target_platform: PlatformEnum = PlatformEnum.OZON
    category: str | None = None
    budget_max_rub: float | None = None
    top_n: int = Field(default=10, ge=1, le=50)


class RecommendationItem(BaseModel):
    product: ProductResponse
    trend_score: float
    confidence: float
    margin_estimate: float | None = None
    signal_sources: list[str] = Field(default_factory=list)
    platform_fit: str | None = None


class RecommendationResponse(BaseModel):
    items: list[RecommendationItem]
    generated_at: datetime


class MarketplaceCompareResponse(BaseModel):
    keyword: str
    platforms: dict[str, dict]


class ChatRequest(BaseModel):
    session_id: uuid.UUID | None = None
    message: str
    stream: bool = True


class ChatSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str | None = None
    created_at: datetime


class ChatMessageResponse(BaseModel):
    role: str
    content: str
    tool_calls: dict | None = None
    created_at: datetime | None = None
