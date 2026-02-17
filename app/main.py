"""Application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app.config import get_settings
from app.database import mongo_database
from app.routers.chat_router import router as chat_router
from app.utils.exceptions import add_exception_handlers
from app.utils.logger import configure_logging


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""

    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name)

    @app.get("/")
    async def root() -> dict:
        """Health check endpoint."""

        return {"status": "ok", "service": settings.app_name}

    app.include_router(chat_router)
    add_exception_handlers(app)

    @app.on_event("startup")
    async def on_startup() -> None:
        await mongo_database.connect()

    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        await mongo_database.disconnect()

    return app


app = create_app()
