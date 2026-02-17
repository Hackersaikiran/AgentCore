"""In-memory rate limiting utilities."""

from __future__ import annotations

import asyncio
from collections import defaultdict, deque
from time import monotonic
from typing import Deque, Dict

from app.config import get_settings
from app.utils.exceptions import RateLimitError


class RateLimiter:
    """Basic sliding-window rate limiter by user."""

    def __init__(self) -> None:
        settings = get_settings()
        self._max_requests = settings.rate_limit_max_requests
        self._window_seconds = settings.rate_limit_window_seconds
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def check(self, user_id: str) -> None:
        """Raise if user exceeds the rate limit."""

        now = monotonic()
        async with self._lock:
            hits = self._hits[user_id]
            while hits and now - hits[0] > self._window_seconds:
                hits.popleft()
            if len(hits) >= self._max_requests:
                raise RateLimitError()
            hits.append(now)
