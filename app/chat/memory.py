import json
import uuid
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.chat.schemas import ChatMessageSchema, ChatSessionSchema
from app.core.config import get_settings
from app.models import ChatMessage, ChatSession


class ChatMemory:
    """In-memory + DB backed session memory."""

    def __init__(self):
        self._cache: dict[str, list[ChatMessageSchema]] = defaultdict(list)

    def get_cached(self, session_id: uuid.UUID) -> list[ChatMessageSchema]:
        return self._cache.get(str(session_id), [])

    def append(self, session_id: uuid.UUID, message: ChatMessageSchema) -> None:
        settings = get_settings()
        messages = self._cache[str(session_id)]
        messages.append(message)
        if len(messages) > settings.chat_memory_max_turns * 2:
            self._cache[str(session_id)] = messages[-settings.chat_memory_max_turns * 2 :]

    async def load_session(self, session: AsyncSession, session_id: uuid.UUID) -> ChatSessionSchema:
        result = await session.execute(
            select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at)
        )
        messages = [
            ChatMessageSchema(role=m.role, content=m.content, tool_calls=m.tool_calls)
            for m in result.scalars().all()
        ]
        self._cache[str(session_id)] = messages
        return ChatSessionSchema(id=session_id, messages=messages)

    async def save_message(
        self,
        db: AsyncSession,
        session_id: uuid.UUID,
        role: str,
        content: str,
        tool_calls: dict | None = None,
    ) -> None:
        db.add(
            ChatMessage(session_id=session_id, role=role, content=content, tool_calls=tool_calls)
        )
        await db.flush()
        self.append(session_id, ChatMessageSchema(role=role, content=content, tool_calls=tool_calls))

    async def create_session(self, db: AsyncSession, user_id: str | None = None) -> ChatSession:
        chat_session = ChatSession(user_id=user_id)
        db.add(chat_session)
        await db.flush()
        return chat_session

    async def get_or_create(
        self, db: AsyncSession, session_id: uuid.UUID | None, user_id: str | None = None
    ) -> ChatSession:
        if session_id:
            result = await db.execute(select(ChatSession).where(ChatSession.id == session_id))
            existing = result.scalar_one_or_none()
            if existing:
                return existing
        return await self.create_session(db, user_id)


chat_memory = ChatMemory()
