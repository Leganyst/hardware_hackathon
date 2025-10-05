"""Модель показаний датчика."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Reading(Base):
    """Запись телеметрии, полученная от датчика."""

    __tablename__ = "readings"
    __table_args__ = (
        Index("ix_readings_sensor_time", "sensor_id", "timestamp"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sensor_id: Mapped[int] = mapped_column(ForeignKey("sensors.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    value: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False)

    sensor: Mapped["Sensor"] = relationship("Sensor", back_populates="readings")
