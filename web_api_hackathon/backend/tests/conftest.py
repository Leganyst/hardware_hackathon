"""Общие фикстуры для тестов backend."""

import asyncio
import os
from pathlib import Path
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient

TEST_DB_PATH = Path(__file__).parent / "test.db"
os.environ.setdefault("SQLALCHEMY_DATABASE_URI", f"sqlite+aiosqlite:///{TEST_DB_PATH}")

from app.main import app  # noqa: E402  pylint: disable=wrong-import-position
from app.db.base import Base  # noqa: E402
from app.db.session import get_engine, get_sessionmaker  # noqa: E402

engine = get_engine()
# AsyncSessionLocal = get_sessionmaker()

@pytest.fixture(scope="session")
def event_loop() -> asyncio.AbstractEventLoop:
    """Создать отдельный event loop для pytest."""

    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database() -> AsyncGenerator[None, None]:
    """Подготовить тестовую БД перед запуском кейсов."""

    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest_asyncio.fixture()
async def client() -> AsyncGenerator[AsyncClient, None]:
    """HTTP-клиент для тестов API."""

    async with AsyncClient(app=app, base_url="http://test") as async_client:
        yield async_client
