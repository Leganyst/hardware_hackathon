"""Реестр роутеров FastAPI."""

from . import health, metrics, ml, readings, sensors

__all__ = [
    "health",
    "metrics",
    "ml",
    "readings",
    "sensors",
]
