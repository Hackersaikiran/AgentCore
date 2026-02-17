"""Chat API routes."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import List
from uuid import uuid4

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.rate_limiter import RateLimiter
from app.database import get_database
from app.models.conversation import ConversationMessage
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.llm_service import LLMService
from app.utils.exceptions import DatabaseError


router = APIRouter(prefix="/chat", tags=["chat"])
_rate_limiter = RateLimiter()


def get_llm_service() -> LLMService:
    """Dependency provider for LLM service."""

    return LLMService()


def get_rate_limiter() -> RateLimiter:
    """Dependency provider for rate limiter."""

    return _rate_limiter


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
    llm_service: LLMService = Depends(get_llm_service),
    rate_limiter: RateLimiter = Depends(get_rate_limiter),
) -> ChatResponse:
    """Send a message to the agent and receive a response."""

    await rate_limiter.check(payload.user_id)
    logger = logging.getLogger(__name__)

    session_id = payload.session_id or str(uuid4())
    collection = db.get_collection("conversations")

    try:
        history_cursor = collection.find(
            {"user_id": payload.user_id, "session_id": session_id}
        ).sort("created_at", 1)
        history = await history_cursor.to_list(length=50)
    except Exception as exc:  # noqa: BLE001
        raise DatabaseError(str(exc)) from exc

    messages: List[dict] = [
        {"role": item["role"], "content": item["content"]} for item in history
    ]
    messages.append({"role": "user", "content": payload.message})

    llm_response = await llm_service.generate_response(messages)

    user_message = ConversationMessage(
        user_id=payload.user_id,
        session_id=session_id,
        role="user",
        content=payload.message,
    )
    ai_message = ConversationMessage(
        user_id=payload.user_id,
        session_id=session_id,
        role="assistant",
        content=llm_response.content,
        tokens=llm_response.tokens_used,
    )

    try:
        await collection.insert_many(
            [user_message.to_mongo(), ai_message.to_mongo()]
        )
    except Exception as exc:  # noqa: BLE001
        raise DatabaseError(str(exc)) from exc

    logger.info(
        "chat_completed",
        extra={"user_id": payload.user_id, "session_id": session_id},
    )

    return ChatResponse(
        session_id=session_id,
        response=llm_response.content,
        tokens_used=llm_response.tokens_used,
        created_at=datetime.now(timezone.utc),
    )
