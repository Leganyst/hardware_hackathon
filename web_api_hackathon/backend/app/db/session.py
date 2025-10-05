"""Создание соединения с БД и сессий SQLAlchemy."""

import os
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

_engine = None
_SessionMaker = None


def get_engine():
    """Создаёт (или возвращает уже созданный) движок с актуальным URI из окружения."""
    global _engine, _SessionMaker

    if _engine is None:
        # читаем настройки только при первом вызове
        settings = get_settings()
        db_uri = os.getenv("SQLALCHEMY_DATABASE_URI", settings.sqlalchemy_database_uri)
        _engine = create_async_engine(db_uri, echo=settings.debug, future=True)
        _SessionMaker = async_sessionmaker(bind=_engine, expire_on_commit=False, class_=AsyncSession)
    return _engine


def get_sessionmaker():
    """Возвращает sessionmaker, связанный с engine."""
    if _SessionMaker is None:
        get_engine()
    return _SessionMaker


async def get_session() -> AsyncSession:
    """Асинхронный генератор сессий для зависимостей FastAPI."""
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        yield session
