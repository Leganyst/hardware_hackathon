"""Dependencies for ML endpoints."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from app.core.config import get_settings
from app.ml.manager import YoloModelManager


@lru_cache
def get_yolo_manager() -> YoloModelManager:
    """Return a cached YOLO model manager instance."""

    settings = get_settings()
    models_dir = Path(settings.ml_models_dir)
    return YoloModelManager(
        models_dir=models_dir,
        default_model=settings.ml_default_model,
        image_size=settings.ml_image_size,
        conf_threshold=settings.ml_conf_threshold,
        iou_threshold=settings.ml_iou_threshold,
        apply_clahe=settings.ml_apply_clahe,
        apply_invert=settings.ml_apply_invert,
    )

