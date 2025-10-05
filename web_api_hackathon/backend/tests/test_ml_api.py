"""Tests for ML API endpoints (using a stubbed YOLO manager)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.api.deps import ml as ml_deps
from app.ml.manager import BoundingBox, Detection, ModelSummary, PredictionResult
from app.main import app


class DummyManager:
    def __init__(self) -> None:
        self.models_dir = Path("/tmp/ml-models")
        self._summary = ModelSummary(
            name="demo",
            weights_path=self.models_dir / "demo/best.pt",
            size_bytes=123,
            classes={0: "defect"},
        )
        self._result = PredictionResult(
            model_name="demo",
            detections=[
                Detection(
                    class_id=0,
                    label="defect",
                    confidence=0.9,
                    bbox=BoundingBox(x1=1.0, y1=2.0, x2=3.0, y2=4.0),
                )
            ],
            image_width=640,
            image_height=480,
            preprocessing={"clahe": False, "invert": False},
            annotated_image_base64=None,
        )

    def list_models(self):  # noqa: D401 - protocol compat
        return [self._summary]

    def predict(self, *_args, **_kwargs):  # noqa: D401 - protocol compat
        return self._result


@pytest.fixture(autouse=True)
def override_manager():
    manager = DummyManager()
    app.dependency_overrides[ml_deps.get_yolo_manager] = lambda: manager
    yield
    app.dependency_overrides.pop(ml_deps.get_yolo_manager, None)


@pytest.mark.asyncio()
async def test_ml_models_list(client):
    response = await client.get("/api/v1/ml/models")
    assert response.status_code == 200
    payload = response.json()
    assert payload == [
        {
            "name": "demo",
            "weights_path": "demo/best.pt",
            "size_bytes": 123,
            "classes": {"0": "defect"},
        }
    ]


@pytest.mark.asyncio()
async def test_ml_detection(client):
    files = {"file": ("test.jpg", b"fake-bytes", "image/jpeg")}
    response = await client.post("/api/v1/ml/detect", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["model"]["name"] == "demo"
    assert data["detections"][0]["label"] == "defect"
