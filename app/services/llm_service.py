"""LLM service integration using Hugging Face InferenceClient."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Iterable

from huggingface_hub import InferenceClient

from app.config import get_settings
from app.utils.exceptions import LLMServiceError


@dataclass
class LLMResponse:
    """LLM response data for downstream usage."""

    content: str
    tokens_used: int


class LLMService:
    """Service wrapper around Hugging Face InferenceClient."""

    def __init__(self) -> None:
        settings = get_settings()
        self._client = InferenceClient(
            model=settings.hf_model,
            token=settings.hf_api_key,
        )
        self._max_retries = settings.llm_max_retries
        self._retry_backoff = settings.llm_retry_backoff_seconds
        self._timeout = settings.llm_timeout_seconds
        self._logger = logging.getLogger(__name__)

    async def generate_response(
        self, messages: Iterable[dict[str, str]]
    ) -> LLMResponse:
        """Generate a response from the LLM with retry logic."""

        attempt = 0
        last_exc: Exception | None = None

        message_list = list(messages)

        while attempt < self._max_retries:
            try:
                # Run sync InferenceClient call in thread pool
                response = await asyncio.to_thread(
                    self._client.chat_completion,
                    messages=message_list,
                    max_tokens=256,
                )
                content = response.choices[0].message.content or ""
                return LLMResponse(content=content, tokens_used=0)
            except Exception as exc:  # noqa: BLE001 - surface LLM errors upstream
                attempt += 1
                last_exc = exc
                self._logger.warning(
                    "llm_request_failed", extra={"attempt": attempt, "error": str(exc)}
                )
                if attempt < self._max_retries:
                    await asyncio.sleep(self._retry_backoff * attempt)

        raise LLMServiceError(str(last_exc) if last_exc else "LLM failure")
