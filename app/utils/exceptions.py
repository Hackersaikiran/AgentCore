"""Custom exception types and handlers."""

from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base application error with structured payload."""

    def __init__(self, message: str, status_code: int = 500, code: str = "error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to a JSON-serializable payload."""

        return {"error": self.code, "message": self.message}


class LLMServiceError(AppError):
    """Raised when the LLM service fails."""

    def __init__(self, message: str = "LLM service failure"):
        super().__init__(message, status_code=502, code="llm_error")


class DatabaseError(AppError):
    """Raised when database operations fail."""

    def __init__(self, message: str = "Database operation failed"):
        super().__init__(message, status_code=500, code="database_error")


class RateLimitError(AppError):
    """Raised when a user exceeds the rate limit."""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, status_code=429, code="rate_limit")


def add_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers."""

    logger = logging.getLogger(__name__)

    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        logger.warning("application_error", extra={"code": exc.code})
        return JSONResponse(status_code=exc.status_code, content=exc.to_dict())

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("unexpected_error")
        return JSONResponse(
            status_code=500,
            content={"error": "internal_error", "message": "Unexpected error"},
        )
