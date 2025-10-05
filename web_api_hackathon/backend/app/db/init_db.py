"""Инициализация БД и заполнение базовыми данными."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.sensor import Sensor

DEFAULT_SENSORS: Sequence[tuple[str, str, str]] = (
    ("Температура", "temperature", "°C"),
    ("Влажность", "humidity", "%"),
    ("Дым", "smoke", "ppm"),
    ("Огонь", "fire", "lvl"),
    ("Вибрация", "vibration", "m/s²"),
)


async def init_db(session: AsyncSession) -> None:
    """Убедиться, что базовые датчики присутствуют."""

    slugs = [slug for _, slug, _ in DEFAULT_SENSORS]
    existing = await session.scalars(select(Sensor.slug).where(Sensor.slug.in_(slugs)))
    present = set(existing)

    for name, slug, unit in DEFAULT_SENSORS:
        if slug in present:
            continue
        session.add(Sensor(name=name, slug=slug, unit=unit))

    await session.commit()
