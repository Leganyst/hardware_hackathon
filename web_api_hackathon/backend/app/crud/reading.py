"""Функции доступа к таблице показаний."""

from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from typing import List

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reading import Reading
from app.models.sensor import Sensor
from app.schemas.metrics import SensorPoint
from app.schemas.reading import ReadingBulkItem, ReadingsQuery


class ReadingCRUD:
    """CRUD-операции для показаний."""

    async def create(self, session: AsyncSession, sensor: Sensor, value: float, timestamp: datetime | None) -> Reading:
        """Создать запись показаний."""

        payload = {"sensor_id": sensor.id, "value": value}
        if timestamp is not None:
            payload["timestamp"] = timestamp
        reading = Reading(**payload)
        session.add(reading)
        await session.commit()
        await session.refresh(reading)
        return reading

    async def create_bulk(self, session: AsyncSession, sensor_map: dict[str, Sensor], items: Sequence[ReadingBulkItem]) -> None:
        """Пакетная вставка показаний."""

        payload = []
        for item in items:
            sensor = sensor_map.get(item.sensor_slug)
            if not sensor:
                continue
            data = {"sensor_id": sensor.id, "value": item.value}
            if item.timestamp is not None:
                data["timestamp"] = item.timestamp
            payload.append(Reading(**data))
        if not payload:
            return
        session.add_all(payload)
        await session.commit()

    async def list(self, session: AsyncSession, params: ReadingsQuery) -> List[dict]:
        """Выборка показаний по параметрам."""

        stmt: Select = select(
            Reading.id,
            Reading.sensor_id,
            Reading.timestamp,
            Reading.value,
            Sensor.slug,
        ).join(Sensor)
        if params.sensor_slug:
            stmt = stmt.where(Sensor.slug == params.sensor_slug)
        order = Reading.timestamp.asc() if params.sort == "asc" else Reading.timestamp.desc()
        stmt = stmt.order_by(order).limit(params.limit)
        result = await session.execute(stmt)
        rows = result.all()
        return [
            {
                "id": row.id,
                "sensor_id": row.sensor_id,
                "timestamp": row.timestamp,
                "value": float(row.value),
                "sensor_slug": row.slug,
            }
            for row in rows
        ]

    async def latest(self, session: AsyncSession, sensor_slug: str) -> dict | None:
        """Последняя запись по slug датчика."""

        stmt = (
            select(
                Reading.id,
                Reading.sensor_id,
                Reading.timestamp,
                Reading.value,
                Sensor.slug,
            )
            .join(Sensor)
            .where(Sensor.slug == sensor_slug)
            .order_by(Reading.timestamp.desc())
            .limit(1)
        )
        result = await session.execute(stmt)
        row = result.first()
        if not row:
            return None
        return {
            "id": row.id,
            "sensor_id": row.sensor_id,
            "timestamp": row.timestamp,
            "value": float(row.value),
            "sensor_slug": row.slug,
        }

    async def summary(self, session: AsyncSession, window_hours: int) -> List[SensorPoint]:
        """Агрегированная статистика показаний за окно времени."""

        window_start = datetime.now(timezone.utc) - timedelta(hours=window_hours)

        aggregates = (
            select(
                Reading.sensor_id.label("sensor_id"),
                func.count(Reading.id).label("samples"),
                func.min(Reading.value).label("min_value"),
                func.max(Reading.value).label("max_value"),
                func.avg(Reading.value).label("avg_value"),
                func.max(Reading.timestamp).label("last_timestamp"),
            )
            .where(Reading.timestamp >= window_start)
            .group_by(Reading.sensor_id)
            .subquery()
        )

        last_value_subquery = (
            select(Reading.value)
            .where(
                Reading.sensor_id == Sensor.id,
                Reading.timestamp >= window_start,
            )
            .order_by(Reading.timestamp.desc())
            .limit(1)
            .correlate(Sensor)
            .scalar_subquery()
        )

        stmt = (
            select(
                Sensor.id,
                Sensor.name,
                Sensor.slug,
                Sensor.unit,
                aggregates.c.samples,
                aggregates.c.min_value,
                aggregates.c.max_value,
                aggregates.c.avg_value,
                aggregates.c.last_timestamp,
                last_value_subquery.label("last_value"),
            )
            .outerjoin(aggregates, aggregates.c.sensor_id == Sensor.id)
            .order_by(Sensor.id)
        )

        rows = (await session.execute(stmt)).mappings().all()

        points: List[SensorPoint] = []
        for row in rows:
            points.append(
                SensorPoint(
                    sensor_id=row["id"],
                    sensor_name=row["name"],
                    sensor_slug=row["slug"],
                    unit=row["unit"],
                    last_value=float(row["last_value"]) if row["last_value"] is not None else None,
                    last_timestamp=row["last_timestamp"],
                    min_value=float(row["min_value"]) if row["min_value"] is not None else None,
                    max_value=float(row["max_value"]) if row["max_value"] is not None else None,
                    avg_value=float(row["avg_value"]) if row["avg_value"] is not None else None,
                    samples=int(row["samples"]) if row["samples"] is not None else 0,
                )
            )
        return points


reading_crud = ReadingCRUD()
