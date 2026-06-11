import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.chat.agent import ChatAgent
from app.chat.memory import chat_memory
from app.core.database import get_db
from app.core.security import verify_api_key
from app.models import ChatMessage, ChatSession
from app.schemas import ChatMessageResponse, ChatRequest, ChatSessionResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_session(
    user_id: str | None = None,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    session = await chat_memory.create_session(db, user_id)
    return ChatSessionResponse.model_validate(session)


@router.get("/sessions/{session_id}", response_model=list[ChatMessageResponse])
async def get_session_history(
    session_id: uuid.UUID,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at)
    )
    messages = result.scalars().all()
    if not messages:
        exists = await db.execute(select(ChatSession).where(ChatSession.id == session_id))
        if not exists.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Session not found")
    return [
        ChatMessageResponse(
            role=m.role,
            content=m.content,
            tool_calls=m.tool_calls,
            created_at=m.created_at,
        )
        for m in messages
    ]


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: uuid.UUID,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(ChatSession).where(ChatSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await db.delete(session)
    return {"status": "deleted", "session_id": str(session_id)}


@router.post("")
async def chat(
    req: ChatRequest,
    _: str = Depends(verify_api_key),
    db: AsyncSession = Depends(get_db),
):
    chat_session = await chat_memory.get_or_create(db, req.session_id)
    agent = ChatAgent(db)

    if req.stream:
        return StreamingResponse(
            agent.chat_stream(chat_session.id, req.message),
            media_type="text/event-stream",
        )

    reply, tool_calls, data = await agent.chat(chat_session.id, req.message)
    return {
        "session_id": str(chat_session.id),
        "text": reply,
        "tool_calls": tool_calls,
        "data": data,
    }
