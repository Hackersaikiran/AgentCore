"""Async MongoDB connection utilities."""

from __future__ import annotations

import logging
from typing import AsyncIterator

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import get_settings
from app.utils.exceptions import DatabaseError


class MongoDatabase:
    """MongoDB client wrapper for lifecycle management."""

    def __init__(self) -> None:
        self._client: AsyncIOMotorClient | None = None
        self._db: AsyncIOMotorDatabase | None = None
        self._logger = logging.getLogger(__name__)

    async def connect(self) -> None:
        """Create the MongoDB client and select database."""

        settings = get_settings()
        self._client = AsyncIOMotorClient(settings.mongodb_uri)
        self._db = self._client[settings.mongodb_db]
        self._logger.info("mongodb_connected")

    async def disconnect(self) -> None:
        """Close the MongoDB client connection."""

        if self._client:
            self._client.close()
            self._logger.info("mongodb_disconnected")

    def get_database(self) -> AsyncIOMotorDatabase:
        """Return an active database handle."""

        if self._db is None:
            raise DatabaseError("Database not initialized")
        return self._db


mongo_database = MongoDatabase()


async def get_database() -> AsyncIterator[AsyncIOMotorDatabase]:
    """FastAPI dependency for MongoDB access."""

    try:
        yield mongo_database.get_database()
    except Exception as exc:  # noqa: BLE001 - ensure database errors are captured
        raise DatabaseError(str(exc)) from exc
