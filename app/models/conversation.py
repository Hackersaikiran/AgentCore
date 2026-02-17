"""Domain models for conversations."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

from pydantic import BaseModel, Field


class ConversationMessage(BaseModel):
    """Represents a single message in a conversation."""

    user_id: str
    session_id: str
    role: str
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tokens: int | None = None

    def to_mongo(self) -> Dict[str, Any]:
        """Serialize the model for MongoDB insertion."""

        return self.model_dump()
