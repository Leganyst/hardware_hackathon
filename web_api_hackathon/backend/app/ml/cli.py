"""Small CLI helper to run YOLO inference without hitting the API."""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from app.core.config import get_settings
from app.ml.manager import YoloModelManager


def build_manager() -> YoloModelManager:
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Run YOLO detection using the local models")
    parser.add_argument("image", type=Path, help="Path to the input image")
    parser.add_argument("--model", dest="model", help="Model name (defaults to settings value)")
    parser.add_argument("--output", dest="output", type=Path, help="Optional path to save annotated image")
    parser.add_argument("--return-image", dest="return_image", action="store_true", help="Return annotated image")
    parser.add_argument("--conf", dest="conf", type=float, help="Override confidence threshold")
    parser.add_argument("--iou", dest="iou", type=float, help="Override IoU threshold")
    parser.add_argument("--clahe", dest="clahe", action="store_true", help="Apply CLAHE contrast enhancement")
    parser.add_argument("--invert", dest="invert", action="store_true", help="Invert grayscale image prior to detection")

    args = parser.parse_args()

    manager = build_manager()
    result = manager.predict(
        image_bytes=args.image.read_bytes(),
        model_name=args.model,
        conf=args.conf,
        iou=args.iou,
        return_image=args.return_image or args.output is not None,
        apply_clahe=args.clahe,
        apply_invert=args.invert,
    )

    summary = {
        "model": result.model_name,
        "image": {
            "width": result.image_width,
            "height": result.image_height,
        },
        "preprocessing": result.preprocessing,
        "detections": [
            {
                "class_id": det.class_id,
                "label": det.label,
                "confidence": det.confidence,
                "bbox": {
                    "x1": det.bbox.x1,
                    "y1": det.bbox.y1,
                    "x2": det.bbox.x2,
                    "y2": det.bbox.y2,
                },
            }
            for det in result.detections
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.output and result.annotated_image_base64:
        args.output.write_bytes(base64.b64decode(result.annotated_image_base64))


if __name__ == "__main__":
    main()

