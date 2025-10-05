"""Точка входа FastAPI-приложения."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints import health, metrics, ml, readings, sensors
from app.core.config import get_settings
from app.db.base import Base
from app.db.init_db import init_db
from app.db.session import get_engine, get_sessionmaker

# Настройки
settings = get_settings()

# Приложение
app = FastAPI(
    title=settings.project_name,
    debug=settings.debug,
    docs_url=settings.docs_url,
    openapi_url=settings.openapi_url,
)

# CORS
if settings.backend_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.backend_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Роутеры
app.include_router(health.router, prefix=settings.api_v1_prefix)
app.include_router(sensors.router, prefix=settings.api_v1_prefix)
app.include_router(readings.router, prefix=settings.api_v1_prefix)
app.include_router(metrics.router, prefix=settings.api_v1_prefix)
app.include_router(ml.router, prefix=settings.api_v1_prefix)

# Инициализация движка и фабрики сессий (современный API)
engine = get_engine()
SessionMaker = get_sessionmaker()


@app.on_event("startup")
async def on_startup() -> None:
    """Создать таблицы и заполнить базовые данные."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionMaker() as session:
        await init_db(session)
