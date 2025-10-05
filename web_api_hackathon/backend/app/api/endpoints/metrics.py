"""Агрегированная статистика по датчикам."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps.db import get_db
from app.core.config import get_settings
from app.crud.reading import reading_crud
from app.schemas.metrics import SensorPoint

router = APIRouter(prefix="/sensors", tags=["Metrics"])

settings = get_settings()


@router.get("/summary", response_model=list[SensorPoint], summary="Сводка по датчикам")
async def sensors_summary(
    hours: int = Query(settings.default_time_window_hours, ge=1, le=168),
    db: AsyncSession = Depends(get_db),
) -> list[SensorPoint]:
    """Вернуть агрегированные показатели по каждому датчику."""

    return await reading_crud.summary(db, hours)
