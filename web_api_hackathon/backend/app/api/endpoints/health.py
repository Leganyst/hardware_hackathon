"""Проверка состояния сервиса."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health", summary="Проверка состояния")
async def healthcheck() -> dict[str, str]:
    """Простой ответ для систем мониторинга."""

    return {"status": "ok"}
