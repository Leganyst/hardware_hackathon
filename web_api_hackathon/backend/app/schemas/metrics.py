"""Схемы агрегированной статистики."""

from datetime import datetime

from pydantic import BaseModel, Field


class SensorPoint(BaseModel):
    """Последнее значение датчика с агрегатами."""

    sensor_id: int
    sensor_name: str
    sensor_slug: str
    unit: str
    last_value: float | None = Field(None, description="Последнее измерение")
    last_timestamp: datetime | None = Field(None, description="Время последнего измерения")
    min_value: float | None = None
    max_value: float | None = None
    avg_value: float | None = None
    samples: int = 0
