"""Схемы Pydantic для показаний."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ReadingBase(BaseModel):
    """Повторяемые атрибуты показания."""

    value: float = Field(..., description="Измеренное значение")
    timestamp: Optional[datetime] = Field(None, description="Время измерения (UTC)")


class ReadingCreate(ReadingBase):
    """Создание показания по slug датчика."""

    sensor_slug: str = Field(..., max_length=64, description="Идентификатор датчика")


class ReadingInDBBase(BaseModel):
    """Базовая схема показания, возвращаемого из БД."""

    id: int
    sensor_id: int
    timestamp: datetime
    value: float

    class Config:
        orm_mode = True


class ReadingRead(ReadingInDBBase):
    """Ответ API для одной записи."""

    sensor_slug: Optional[str] = None


class ReadingBulkItem(BaseModel):
    """Элемент пакетной загрузки показаний."""

    sensor_slug: str
    value: float
    timestamp: Optional[datetime] = None


class ReadingBulkIn(BaseModel):
    """Тело запросов /readings/bulk."""

    items: List[ReadingBulkItem]


class ReadingsQuery(BaseModel):
    """Параметры выборки показаний."""

    sensor_slug: str | None = Field(None, description="Фильтр по датчику")
    limit: int = Field(100, ge=1, le=1000, description="Количество записей")
    sort: str | None = Field("desc", regex=r"^(asc|desc)$", description="Порядок сортировки")
