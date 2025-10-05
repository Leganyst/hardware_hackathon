"""Операции доступа к данным датчиков."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.sensor import Sensor
from app.schemas.sensor import SensorCreate, SensorUpdate


class SensorCRUD:
    """CRUD-операции по таблице датчиков."""

    async def get_multi(self, session: AsyncSession) -> list[Sensor]:
        """Вернуть список датчиков."""

        result = await session.scalars(select(Sensor).order_by(Sensor.id))
        return list(result.all())

    async def get_by_id(self, session: AsyncSession, sensor_id: int) -> Sensor | None:
        """Получить датчик по id."""

        return await session.get(Sensor, sensor_id)

    async def get_by_slug(self, session: AsyncSession, slug: str) -> Sensor | None:
        """Получить датчик по slug."""

        result = await session.scalars(select(Sensor).where(Sensor.slug == slug))
        return result.first()

    async def create(self, session: AsyncSession, data: SensorCreate) -> Sensor:
        """Создать новый датчик."""

        sensor = Sensor(**data.dict())
        session.add(sensor)
        try:
            await session.commit()
        except IntegrityError as exc:
            await session.rollback()
            raise exc
        await session.refresh(sensor)
        return sensor

    async def update(self, session: AsyncSession, sensor: Sensor, data: SensorUpdate) -> Sensor:
        """Обновить существующий датчик."""

        for field, value in data.dict(exclude_unset=True).items():
            setattr(sensor, field, value)
        await session.commit()
        await session.refresh(sensor)
        return sensor

    async def delete(self, session: AsyncSession, sensor: Sensor) -> None:
        """Удалить датчик."""

        await session.delete(sensor)
        await session.commit()


sensor_crud = SensorCRUD()
