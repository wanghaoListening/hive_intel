import json
from collections.abc import AsyncGenerator
from typing import Any

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.chat.memory import chat_memory
from app.chat.prompts import SYSTEM_PROMPT
from app.chat.schemas import TOOL_DEFINITIONS
from app.chat.tools import ToolExecutor
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ChatAgent:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.settings = get_settings()
        self.tool_executor = ToolExecutor(session)
        self.client = (
            AsyncOpenAI(api_key=self.settings.llm_api_key) if self.settings.llm_api_key else None
        )

    async def _call_llm(self, messages: list[dict[str, Any]]) -> Any:
        if not self.client:
            return None
        return await self.client.chat.completions.create(
            model=self.settings.llm_model,
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
        )

    async def _fallback_response(self, user_message: str) -> tuple[str, list[dict], dict | None]:
        """Rule-based fallback when LLM is not configured."""
        msg = user_message.lower()
        tool_calls_made = []

        if "ozon" in msg and ("火" in msg or "热" in msg or "爆款" in msg):
            result = await self.tool_executor.execute(
                "get_hot_products", {"platform": "ozon", "top_n": 5}
            )
            tool_calls_made.append({"name": "get_hot_products", "arguments": {"platform": "ozon"}})
            data = json.loads(result)
            items = data.get("items", [])
            if not items:
                return "暂无 Ozon 爆款数据，请先触发数据采集任务 sync_ozon_products。", tool_calls_made, data
            lines = ["Ozon 近期潜力爆款 Top5："]
            for i, item in enumerate(items[:5], 1):
                p = item.get("product", {})
                lines.append(
                    f"{i}. {p.get('title_ru') or p.get('title')} — 趋势分 {item.get('trend_score', 'N/A')}，"
                    f"信号来源: {', '.join(item.get('signal_sources', []))}"
                )
            return "\n".join(lines), tool_calls_made, data

        if "wb" in msg or "wildberries" in msg:
            result = await self.tool_executor.execute(
                "get_hot_products", {"platform": "wildberries", "top_n": 5}
            )
            tool_calls_made.append({"name": "get_hot_products", "arguments": {"platform": "wildberries"}})
            data = json.loads(result)
            items = data.get("items", [])
            lines = ["Wildberries 近期潜力爆款："]
            for i, item in enumerate(items[:5], 1):
                p = item.get("product", {})
                lines.append(f"{i}. {p.get('title_ru') or p.get('title')} — 趋势分 {item.get('trend_score')}")
            return "\n".join(lines) if items else "暂无 WB 数据。", tool_calls_made, data

        if "趋势" in msg or "搜索" in msg or "yandex" in msg:
            result = await self.tool_executor.execute("get_keyword_trends", {"keyword": ""})
            tool_calls_made.append({"name": "get_keyword_trends", "arguments": {}})
            data = json.loads(result)
            kws = data.get("keywords", [])
            lines = ["Yandex 搜索趋势关键词："]
            for k in kws[:5]:
                lines.append(f"- {k.get('keyword')}: 搜索量 {k.get('search_volume')}, WoW {k.get('growth_rate_wow')}")
            return "\n".join(lines) if kws else "暂无搜索趋势数据。", tool_calls_made, data

        return (
            "你好！我是 Hive Intel 选品助手。你可以问我：\n"
            "- Ozon/WB 最近什么最火？\n"
            "- 某关键词的 Yandex 搜索趋势\n"
            "- 跨平台竞争对比\n\n"
            "（提示：配置 LLM_API_KEY 后可获得更智能的多轮对话体验）",
            tool_calls_made,
            None,
        )

    async def chat(
        self, session_id, user_message: str
    ) -> tuple[str, list[dict], dict | None]:
        await chat_memory.load_session(self.session, session_id)
        history = chat_memory.get_cached(session_id)

        await chat_memory.save_message(self.session, session_id, "user", user_message)

        messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        for m in history:
            messages.append({"role": m.role, "content": m.content})
        messages.append({"role": "user", "content": user_message})

        tool_calls_made: list[dict] = []
        structured_data: dict | None = None

        if self.client:
            response = await self._call_llm(messages)
            choice = response.choices[0]
            if choice.message.tool_calls:
                messages.append(choice.message.model_dump())
                for tool_call in choice.message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)
                    tool_calls_made.append({"name": fn_name, "arguments": fn_args})
                    result = await self.tool_executor.execute(fn_name, fn_args)
                    structured_data = json.loads(result)
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result,
                        }
                    )
                final = await self.client.chat.completions.create(
                    model=self.settings.llm_model,
                    messages=messages,
                )
                reply = final.choices[0].message.content or ""
            else:
                reply = choice.message.content or ""
        else:
            reply, tool_calls_made, structured_data = await self._fallback_response(user_message)

        await chat_memory.save_message(
            self.session,
            session_id,
            "assistant",
            reply,
            tool_calls={"calls": tool_calls_made} if tool_calls_made else None,
        )
        return reply, tool_calls_made, structured_data

    async def chat_stream(self, session_id, user_message: str) -> AsyncGenerator[str, None]:
        reply, tool_calls, data = await self.chat(session_id, user_message)
        event = {
            "type": "message",
            "text": reply,
            "tool_calls": tool_calls,
            "data": data,
        }
        yield f"data: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"
        yield "data: [DONE]\n\n"
