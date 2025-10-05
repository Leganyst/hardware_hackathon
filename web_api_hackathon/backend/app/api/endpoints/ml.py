"""Endpoints exposing YOLO inference as part of the public API."""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.api.deps.ml import get_yolo_manager
from app.ml.exceptions import ImageDecodeError, MLDependencyError, ModelLoadError, ModelNotFoundError
from app.ml.manager import ModelSummary, PredictionResult, YoloModelManager
from app.schemas.ml import BBox, Detection, DetectionResponse, ModelInfo, ModelListItem

router = APIRouter(prefix="/ml", tags=["ML"])


@router.get("/models", response_model=list[ModelListItem], summary="Доступные YOLO модели")
async def list_models(manager: YoloModelManager = Depends(get_yolo_manager)) -> list[ModelListItem]:
    """Return metadata about models discovered in the models directory."""

    summaries = manager.list_models()
    return [_to_model_info(item, manager.models_dir) for item in summaries]


@router.post(
    "/detect",
    response_model=DetectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Запустить детекцию YOLO",
)
async def detect(
    file: UploadFile = File(..., description="Изображение для обработки"),
    model_name: str | None = Form(None, description="Имя модели (по умолчанию из настроек)"),
    conf: float | None = Form(None, description="Порог уверенности"),
    iou: float | None = Form(None, description="Порог IoU"),
    return_image: bool = Form(False, description="Вернуть аннотированное изображение"),
    apply_clahe: bool | None = Form(None, description="Применить CLAHE"),
    apply_invert: bool | None = Form(None, description="Инвертировать изображение"),
    manager: YoloModelManager = Depends(get_yolo_manager),
) -> DetectionResponse:
    """Run YOLO inference against an uploaded image."""

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Файл пустой или не был загружен")

    try:
        result = await asyncio.to_thread(
            manager.predict,
            image_bytes,
            model_name,
            conf=conf,
            iou=iou,
            return_image=return_image,
            apply_clahe=apply_clahe,
            apply_invert=apply_invert,
        )
    except ModelNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ImageDecodeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except MLDependencyError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except ModelLoadError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - unexpected failure
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Unexpected error: {exc}") from exc

    return _to_detection_response(result, manager)


def _to_detection_response(result: PredictionResult, manager: YoloModelManager) -> DetectionResponse:
    model_summary = _lookup_model(manager, result.model_name)
    model_info = _to_model_info(model_summary, manager.models_dir) if model_summary else ModelInfo(
        name=result.model_name,
        weights_path="",
        size_bytes=0,
        classes=None,
    )

    detections = [
        Detection(
            class_id=item.class_id,
            label=item.label,
            confidence=item.confidence,
            bbox=BBox(x1=item.bbox.x1, y1=item.bbox.y1, x2=item.bbox.x2, y2=item.bbox.y2),
        )
        for item in result.detections
    ]

    return DetectionResponse(
        model=model_info,
        preprocessing=result.preprocessing,
        image_width=result.image_width,
        image_height=result.image_height,
        detections=detections,
        annotated_image_base64=result.annotated_image_base64,
    )


def _lookup_model(manager: YoloModelManager, name: str) -> ModelSummary | None:
    for item in manager.list_models():
        if item.name == name:
            return item
    return None


def _to_model_info(summary: ModelSummary, base_dir: Path) -> ModelListItem:
    relative_path = _relative_path(summary.weights_path, base_dir)
    return ModelListItem(
        name=summary.name,
        weights_path=relative_path,
        size_bytes=summary.size_bytes,
        classes=summary.classes,
    )


def _relative_path(path: Path, base_dir: Path) -> str:
    try:
        return str(path.relative_to(base_dir))
    except ValueError:
        return str(path)

