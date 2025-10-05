"""Роуты управления датчиками."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps.db import get_db
from app.crud.sensor import sensor_crud
from app.models.sensor import Sensor
from app.schemas.sensor import SensorCreate, SensorRead, SensorUpdate

router = APIRouter(prefix="/sensors", tags=["Sensors"])


@router.get("", response_model=list[SensorRead], summary="Список датчиков")
async def list_sensors(db: AsyncSession = Depends(get_db)) -> list[Sensor]:
    """Вернуть все датчики в порядке регистрации."""

    return await sensor_crud.get_multi(db)


@router.post("", response_model=SensorRead, status_code=status.HTTP_201_CREATED, summary="Создание датчика")
async def create_sensor(sensor_in: SensorCreate, db: AsyncSession = Depends(get_db)) -> Sensor:
    """Создать новый датчик."""

    try:
        return await sensor_crud.create(db, sensor_in)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Датчик со slug уже существует")


@router.patch("/{sensor_id}", response_model=SensorRead, summary="Обновление датчика")
async def update_sensor(sensor_id: int, sensor_in: SensorUpdate, db: AsyncSession = Depends(get_db)) -> Sensor:
    """Обновить поля датчика."""

    sensor = await sensor_crud.get_by_id(db, sensor_id)
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Датчик не найден")
    return await sensor_crud.update(db, sensor, sensor_in)


@router.delete("/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление датчика")
async def delete_sensor(sensor_id: int, db: AsyncSession = Depends(get_db)) -> None:
    """Удалить датчик и его показания."""

    sensor = await sensor_crud.get_by_id(db, sensor_id)
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Датчик не найден")
    await sensor_crud.delete(db, sensor)
