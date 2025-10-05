"""Настройки приложения FastAPI."""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import AnyHttpUrl, BaseSettings, validator


class Settings(BaseSettings):
    """Глобальная конфигурация, считываемая из переменных окружения."""

    project_name: str = "Sensor Monitor API"
    api_v1_prefix: str = "/api/v1"
    docs_url: str = "/api/v1/docs"
    openapi_url: str = "/api/v1/openapi.json"
    debug: bool = False

    sqlalchemy_database_uri: str = "postgresql+asyncpg://postgres:postgres@db:5432/sensordb"

    backend_cors_origins: List[AnyHttpUrl] | List[str] = []

    default_time_window_hours: int = 24

    ml_models_dir: Path = Path("app/ml/models")
    ml_default_model: str | None = None
    ml_image_size: int = 512
    ml_conf_threshold: float = 0.4
    ml_iou_threshold: float = 0.4
    ml_apply_clahe: bool = False
    ml_apply_invert: bool = False
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    @validator("backend_cors_origins", pre=True)
    def assemble_cors(cls, value: Optional[str | List[str]]) -> List[str]:
        """Собрать список доменов, разрешённых для CORS."""

        if not value:
            return []
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Вернуть единственный экземпляр настроек."""

    return Settings()
