"""Runtime management of YOLO models used by the API."""

from __future__ import annotations

import base64
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

from app.ml.exceptions import (
    ImageDecodeError,
    MLDependencyError,
    ModelLoadError,
    ModelNotFoundError,
)

try:  # Optional dependency
    import numpy as np  # type: ignore
except ImportError:  # pragma: no cover - handled at runtime
    np = None  # type: ignore

try:  # Optional dependency
    import cv2  # type: ignore
except ImportError:  # pragma: no cover - handled at runtime
    cv2 = None  # type: ignore

try:  # Optional dependency
    from ultralytics import YOLO  # type: ignore
    from ultralytics.utils.plotting import Annotator, colors  # type: ignore
except ImportError:  # pragma: no cover - handled at runtime
    YOLO = None  # type: ignore
    Annotator = None  # type: ignore
    colors = None  # type: ignore


@dataclass(frozen=True)
class BoundingBox:
    """Axis-aligned bounding box."""

    x1: float
    y1: float
    x2: float
    y2: float


@dataclass(frozen=True)
class Detection:
    """Single detection entry returned by YOLO."""

    bbox: BoundingBox
    confidence: float
    class_id: int
    label: str


@dataclass(frozen=True)
class ModelSummary:
    """Metadata describing an available model."""

    name: str
    weights_path: Path
    size_bytes: int
    classes: Dict[int, str] | None


@dataclass(frozen=True)
class PredictionResult:
    """Structured result of a prediction run."""

    model_name: str
    detections: list[Detection]
    image_width: int
    image_height: int
    preprocessing: dict[str, bool]
    annotated_image_base64: str | None


class YoloModelManager:
    """Lazy loader and runner for YOLO models stored on disk."""

    def __init__(
        self,
        models_dir: Path,
        default_model: str | None = None,
        image_size: int = 512,
        conf_threshold: float = 0.4,
        iou_threshold: float = 0.4,
        apply_clahe: bool = False,
        apply_invert: bool = False,
    ) -> None:
        self.models_dir = models_dir
        self.default_model = default_model
        self.image_size = image_size
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.apply_clahe = apply_clahe
        self.apply_invert = apply_invert

        self._models: dict[str, Any] = {}
        self._locks: dict[str, threading.Lock] = {}
        self._metadata: dict[str, dict[str, Any]] = {}

    # Discovery -----------------------------------------------------------------
    def list_models(self) -> list[ModelSummary]:
        """Return metadata for all discovered models."""

        models: list[ModelSummary] = []
        for name, path in self._discover_models().items():
            size = path.stat().st_size if path.exists() else 0
            classes = self._metadata.get(name, {}).get("names")
            models.append(ModelSummary(name=name, weights_path=path, size_bytes=size, classes=classes))
        return models

    def get_default_model_name(self) -> str:
        """Return the configured default model name or the first available."""

        available = self._discover_models()
        if not available:
            raise ModelNotFoundError("No YOLO models found in the models directory")
        if self.default_model and self.default_model in available:
            return self.default_model
        return next(iter(sorted(available.keys())))

    def _discover_models(self) -> dict[str, Path]:
        """Scan the models directory for weight files."""

        if not self.models_dir.exists():
            return {}

        discovered: dict[str, Path] = {}
        for entry in sorted(self.models_dir.iterdir()):
            if entry.is_dir():
                candidates = [
                    entry / "weights" / "best.pt",
                    entry / "weights" / "last.pt",
                ]
                weights_dir = entry / "weights"
                if weights_dir.exists():
                    candidates.extend(sorted(weights_dir.glob("*.pt")))
                candidates.extend(sorted(entry.glob("*.pt")))
            elif entry.is_file() and entry.suffix == ".pt":
                candidates = [entry]
            else:
                candidates = []

            for candidate in candidates:
                if candidate and candidate.is_file():
                    discovered[entry.name if entry.is_dir() else entry.stem] = candidate
                    break
        return discovered

    # Prediction -----------------------------------------------------------------
    def predict(
        self,
        image_bytes: bytes,
        model_name: str | None = None,
        *,
        conf: float | None = None,
        iou: float | None = None,
        return_image: bool = False,
        apply_clahe: bool | None = None,
        apply_invert: bool | None = None,
    ) -> PredictionResult:
        """Run inference on an image and return structured detections."""

        resolved_name = self._resolve_model_name(model_name)
        model = self._load_model(resolved_name)
        np_module = self._ensure_numpy()
        cv2_module = self._ensure_cv2()

        image = self._decode_image(np_module, cv2_module, image_bytes)
        processed, preprocessing_applied = self._preprocess_image(
            cv2_module,
            image,
            apply_clahe=apply_clahe,
            apply_invert=apply_invert,
        )

        thresholds = {
            "conf": conf if conf is not None else self.conf_threshold,
            "iou": iou if iou is not None else self.iou_threshold,
        }

        try:
            result = model.predict(
                source=processed,
                imgsz=self.image_size,
                conf=thresholds["conf"],
                iou=thresholds["iou"],
                verbose=False,
            )[0]
        except Exception as exc:  # pragma: no cover - runtime error
            raise ModelLoadError(f"Prediction failed for model '{model_name or self.get_default_model_name()}': {exc}") from exc

        detections = self._parse_detections(resolved_name, result, model)
        annotated = self._build_annotation(resolved_name, result, processed, model, cv2_module) if return_image else None
        annotation_b64 = self._encode_annotation(cv2_module, annotated) if annotated is not None else None

        height, width = processed.shape[:2]
        return PredictionResult(
            model_name=resolved_name,
            detections=detections,
            image_width=width,
            image_height=height,
            preprocessing=preprocessing_applied,
            annotated_image_base64=annotation_b64,
        )

    # Loading --------------------------------------------------------------------
    def _load_model(self, model_name: str) -> Any:
        """Load (or fetch cached) YOLO model."""

        yolo_cls = self._ensure_yolo()
        cached = self._models.get(model_name)
        if cached is not None:
            return cached

        lock = self._locks.setdefault(model_name, threading.Lock())
        with lock:
            cached = self._models.get(model_name)
            if cached is not None:
                return cached

            weights_path = self._resolve_model_path(model_name)
            try:
                model = yolo_cls(str(weights_path))
            except Exception as exc:  # pragma: no cover - runtime error
                raise ModelLoadError(f"Failed to load YOLO weights '{weights_path}': {exc}") from exc

            names_map = self._extract_label_map(model)
            self._metadata[model_name] = {"names": names_map}
            self._models[model_name] = model
            return model

    def _resolve_model_name(self, explicit: str | None) -> str:
        if explicit:
            return explicit
        return self.get_default_model_name()

    def _resolve_model_path(self, model_name: str) -> Path:
        model_paths = self._discover_models()
        if model_name not in model_paths:
            raise ModelNotFoundError(f"Model '{model_name}' is not available in '{self.models_dir}'")
        return model_paths[model_name]

    # Parsing --------------------------------------------------------------------
    def _parse_detections(self, model_name: str, result: Any, model: Any) -> list[Detection]:
        """Convert YOLO result object into serialisable dataclasses."""

        boxes = getattr(result, "boxes", None)
        if boxes is None or len(boxes) == 0:
            return []

        names_map = self._metadata.get(model_name, {}).get("names") or self._extract_label_map(model)
        to_numpy = getattr(boxes, "xyxy", None)
        confs = getattr(boxes, "conf", None)
        classes = getattr(boxes, "cls", None)
        if to_numpy is None or confs is None or classes is None:
            return []

        try:
            coords = to_numpy.cpu().numpy()
            conf_values = confs.cpu().numpy()
            cls_values = classes.cpu().numpy().astype(int)
        except Exception:  # pragma: no cover - fallback when tensors missing
            return []

        detections: list[Detection] = []
        for xyxy, conf, cls_id in zip(coords, conf_values, cls_values):
            label = names_map.get(int(cls_id), str(int(cls_id))) if isinstance(names_map, dict) else str(int(cls_id))
            detections.append(
                Detection(
                    bbox=BoundingBox(x1=float(xyxy[0]), y1=float(xyxy[1]), x2=float(xyxy[2]), y2=float(xyxy[3])),
                    confidence=float(conf),
                    class_id=int(cls_id),
                    label=str(label),
                )
            )
        return detections

    def _build_annotation(self, model_name: str, result: Any, image: Any, model: Any, cv2_module: Any) -> Any:
        """Draw bounding boxes over the processed image."""

        if Annotator is None or colors is None:
            raise MLDependencyError("Ultralytics plotting utilities are not available")
        annotator = Annotator(image.copy(), line_width=2, example=str(getattr(model, "names", {})))
        boxes = getattr(result, "boxes", None)
        if boxes is None or len(boxes) == 0:
            return image

        try:
            xyxy = boxes.xyxy.cpu().numpy()
            confs = boxes.conf.cpu().numpy()
            classes = boxes.cls.cpu().numpy().astype(int)
        except Exception:  # pragma: no cover - degrade gracefully
            return image

        names_map = self._metadata.get(model_name, {}).get("names") or self._extract_label_map(model)
        for (x1, y1, x2, y2), conf, cls_id in zip(xyxy, confs, classes):
            label = names_map.get(int(cls_id), str(int(cls_id))) if isinstance(names_map, dict) else str(int(cls_id))
            annotator.box_label((float(x1), float(y1), float(x2), float(y2)), f"{label} {conf:.2f}", color=colors(int(cls_id), True))
        return annotator.result()

    def _encode_annotation(self, cv2_module: Any, image: Any) -> str:
        """Convert annotated image into base64-encoded JPEG string."""

        success, buffer = cv2_module.imencode(".jpg", image)
        if not success:  # pragma: no cover - unlikely but handled
            raise RuntimeError("Failed to encode annotated image")
        return base64.b64encode(buffer.tobytes()).decode("utf-8")

    # Image helpers --------------------------------------------------------------
    def _decode_image(self, np_module: Any, cv2_module: Any, data: bytes) -> Any:
        array = np_module.frombuffer(data, dtype=np_module.uint8)
        image = cv2_module.imdecode(array, cv2_module.IMREAD_COLOR)
        if image is None:
            raise ImageDecodeError("Uploaded file is not a valid image")
        return image

    def _preprocess_image(
        self,
        cv2_module: Any,
        image: Any,
        *,
        apply_clahe: bool | None,
        apply_invert: bool | None,
    ) -> tuple[Any, dict[str, bool]]:
        apply_clahe = self.apply_clahe if apply_clahe is None else apply_clahe
        apply_invert = self.apply_invert if apply_invert is None else apply_invert

        if not apply_clahe and not apply_invert:
            return image, {"clahe": False, "invert": False}

        gray = cv2_module.cvtColor(image, cv2_module.COLOR_BGR2GRAY)
        if apply_clahe:
            clahe = cv2_module.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            gray = clahe.apply(gray)
        if apply_invert:
            gray = 255 - gray
        processed = cv2_module.cvtColor(gray, cv2_module.COLOR_GRAY2BGR)
        return processed, {"clahe": apply_clahe, "invert": apply_invert}

    # Metadata helpers -----------------------------------------------------------
    def _extract_label_map(self, model: Any) -> dict[int, str]:
        names = getattr(model, "names", {})
        if isinstance(names, dict):
            return {int(k): str(v) for k, v in names.items()}
        if isinstance(names, (list, tuple)):
            return {int(idx): str(value) for idx, value in enumerate(names)}
        return {}

    # Dependency guards ----------------------------------------------------------
    def _ensure_numpy(self) -> Any:
        if np is None:
            raise MLDependencyError("Optional dependency 'numpy' is not installed. Install ML extras.")
        return np

    def _ensure_cv2(self) -> Any:
        if cv2 is None:
            raise MLDependencyError("Optional dependency 'opencv-python-headless' is not installed. Install ML extras.")
        return cv2

    def _ensure_yolo(self):
        if YOLO is None:
            raise MLDependencyError("Optional dependency 'ultralytics' is not installed. Install ML extras.")
        return YOLO
