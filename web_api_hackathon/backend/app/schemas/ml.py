"""Pydantic schemas for ML endpoints."""

from __future__ import annotations

from typing import Dict

from pydantic import BaseModel, Field


class BBox(BaseModel):
    x1: float = Field(..., description="Left coordinate in pixels")
    y1: float = Field(..., description="Top coordinate in pixels")
    x2: float = Field(..., description="Right coordinate in pixels")
    y2: float = Field(..., description="Bottom coordinate in pixels")


class Detection(BaseModel):
    class_id: int
    label: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    bbox: BBox


class ModelInfo(BaseModel):
    name: str
    weights_path: str
    size_bytes: int
    classes: Dict[int, str] | None = None


class DetectionResponse(BaseModel):
    model: ModelInfo
    preprocessing: Dict[str, bool]
    image_width: int
    image_height: int
    detections: list[Detection]
    annotated_image_base64: str | None = Field(
        default=None,
        description="Base64 encoded JPEG with drawn bounding boxes",
    )


class ModelListItem(ModelInfo):
    """Alias schema for listing models."""

