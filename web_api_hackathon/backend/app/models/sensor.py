"""Модель датчика."""

from datetime import datetime

from sqlalchemy import DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Sensor(Base):
    """Описание датчика, отправляющего телеметрию."""

    __tablename__ = "sensors"
    __table_args__ = (UniqueConstraint("slug", name="uq_sensor_slug"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    slug: Mapped[str] = mapped_column(String(64), nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    readings: Mapped[list["Reading"]] = relationship(
        "Reading",
        back_populates="sensor",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


from app.models.reading import Reading  # noqa: E402 circular workaround
