import json
import uuid
from typing import Any

from pydantic import BaseModel, Field


class ChatMessageSchema(BaseModel):
    role: str
    content: str
    tool_calls: dict | None = None


class ChatSessionSchema(BaseModel):
    id: uuid.UUID
    messages: list[ChatMessageSchema] = Field(default_factory=list)


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_hot_products",
            "description": "获取指定电商平台的爆款商品 Top-N",
            "parameters": {
                "type": "object",
                "properties": {
                    "platform": {"type": "string", "enum": ["ozon", "wildberries", "yandex_market"]},
                    "category": {"type": "string"},
                    "top_n": {"type": "integer", "default": 10},
                },
                "required": ["platform"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_category_trends",
            "description": "获取类目趋势排行",
            "parameters": {
                "type": "object",
                "properties": {
                    "platform": {"type": "string", "enum": ["ozon", "wildberries", "yandex_market"]},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_keyword_trends",
            "description": "获取 Yandex 关键词搜索趋势",
            "parameters": {
                "type": "object",
                "properties": {"keyword": {"type": "string"}},
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_social_signals",
            "description": "获取 VK/Reddit 社媒热度信号",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string"},
                    "source": {"type": "string", "enum": ["vk", "reddit"]},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recommendations",
            "description": "个性化选品推荐",
            "parameters": {
                "type": "object",
                "properties": {
                    "platform": {"type": "string", "enum": ["ozon", "wildberries", "yandex_market"]},
                    "category": {"type": "string"},
                    "budget_max_rub": {"type": "number"},
                    "top_n": {"type": "integer", "default": 5},
                },
                "required": ["platform"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "compare_marketplaces",
            "description": "跨平台比价和竞争度对比",
            "parameters": {
                "type": "object",
                "properties": {"keyword": {"type": "string"}},
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_product_detail",
            "description": "获取单品详情",
            "parameters": {
                "type": "object",
                "properties": {"product_id": {"type": "string"}},
                "required": ["product_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "关键词搜索商品",
            "parameters": {
                "type": "object",
                "properties": {
                    "q": {"type": "string"},
                    "platform": {"type": "string", "enum": ["ozon", "wildberries", "yandex_market"]},
                    "limit": {"type": "integer", "default": 10},
                },
                "required": ["q"],
            },
        },
    },
]
