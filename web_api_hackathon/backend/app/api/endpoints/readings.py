"""Роуты приёма и выдачи показаний."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps.db import get_db
from app.crud.reading import reading_crud
from app.crud.sensor import sensor_crud
from app.schemas.reading import ReadingBulkIn, ReadingCreate, ReadingRead, ReadingsQuery

router = APIRouter(prefix="/readings", tags=["Readings"])


@router.post("", response_model=ReadingRead, status_code=status.HTTP_201_CREATED, summary="Создать показание")
async def create_reading(payload: ReadingCreate, db: AsyncSession = Depends(get_db)) -> ReadingRead:
    """Принять показание от одного датчика."""

    sensor = await sensor_crud.get_by_slug(db, payload.sensor_slug)
    if not sensor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Датчик не найден")
    reading = await reading_crud.create(db, sensor, payload.value, payload.timestamp)
    return ReadingRead(
        id=reading.id,
        sensor_id=reading.sensor_id,
        sensor_slug=sensor.slug,
        timestamp=reading.timestamp,
        value=float(reading.value),
    )


@router.post("/bulk", status_code=status.HTTP_202_ACCEPTED, summary="Пакет показаний")
async def create_readings_bulk(payload: ReadingBulkIn, db: AsyncSession = Depends(get_db)) -> dict[str, int]:
    """Принять массив показаний за один запрос."""

    if not payload.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Список items пуст")

    slugs = {item.sensor_slug for item in payload.items}
    sensors = await sensor_crud.get_multi(db)
    sensor_map = {sensor.slug: sensor for sensor in sensors if sensor.slug in slugs}

    missing = sorted(slugs - sensor_map.keys())
    if missing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"missing": missing})

    await reading_crud.create_bulk(db, sensor_map, payload.items)
    return {"accepted": len(payload.items)}


@router.get("", response_model=list[ReadingRead], summary="История показаний")
async def list_readings(
    sensor_slug: str | None = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    sort: str = Query("desc", regex="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db),
) -> list[ReadingRead]:
    """Вернуть список показаний с фильтрами."""

    params = ReadingsQuery(sensor_slug=sensor_slug, limit=limit, sort=sort)
    readings = await reading_crud.list(db, params)
    return [ReadingRead(**item) for item in readings]


@router.get("/latest", response_model=ReadingRead | None, summary="Последнее показание датчика")
async def latest_reading(sensor_slug: str, db: AsyncSession = Depends(get_db)) -> ReadingRead | None:
    """Вернуть последнюю запись по датчику, если она существует."""

    reading = await reading_crud.latest(db, sensor_slug)
    return ReadingRead(**reading) if reading else None
