"""Pydantic-схемы для датчиков."""

from datetime import datetime

from pydantic import BaseModel, Field


class SensorBase(BaseModel):
    """Повторно используемые поля датчика."""

    name: str = Field(..., max_length=128, description="Человекочитаемое имя датчика")
    slug: str = Field(..., max_length=64, regex=r"^[a-z0-9_\-]+$", description="Уникальный идентификатор в API")
    unit: str = Field(..., max_length=32, description="Единица измерения")


class SensorCreate(SensorBase):
    """Запрос на создание датчика."""

    pass


class SensorUpdate(BaseModel):
    """Запрос на обновление датчика."""

    name: str | None = Field(None, max_length=128)
    unit: str | None = Field(None, max_length=32)


class SensorInDBBase(SensorBase):
    """Базовое представление датчика из БД."""

    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class SensorRead(SensorInDBBase):
    """Ответ API с полной информацией по датчику."""

    pass
