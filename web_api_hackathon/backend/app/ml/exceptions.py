"""Custom exceptions for the ML layer."""

from __future__ import annotations


class MLDependencyError(RuntimeError):
    """Raised when optional ML dependencies are missing."""


class ModelNotFoundError(LookupError):
    """Raised when the requested model is not available on disk."""


class ModelLoadError(RuntimeError):
    """Raised when a YOLO model cannot be loaded."""


class ImageDecodeError(ValueError):
    """Raised when the uploaded image cannot be decoded by OpenCV."""

