from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


def _int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


def _float(name: str, default: float) -> float:
    return float(os.environ.get(name, default))


def _bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    return default if value is None else value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    api_key: str
    max_image_bytes: int = 12 * 1024 * 1024
    max_pixels: int = 40_000_000
    min_side: int = 200
    max_process_side: int = 3000
    max_concurrency: int = 1
    queue_timeout_s: float = 60.0
    auto_threshold: float = 0.85
    min_line_score: float = 0.0
    use_doc_orientation: bool = False
    device: Optional[str] = None
    enable_mkldnn: bool = False
    cpu_threads: Optional[int] = None

    @staticmethod
    def from_env() -> "Settings":
        api_key = os.environ.get("OCR_SERVICE_API_KEY", "").strip()
        if len(api_key) < 24:
            raise RuntimeError("OCR_SERVICE_API_KEY must be set to a random secret of at least 24 characters.")
        return Settings(
            api_key=api_key,
            max_image_bytes=_int("OCR_SERVICE_MAX_IMAGE_BYTES", 12 * 1024 * 1024),
            max_pixels=_int("OCR_SERVICE_MAX_PIXELS", 40_000_000),
            min_side=_int("OCR_SERVICE_MIN_SIDE", 200),
            max_process_side=_int("OCR_SERVICE_MAX_PROCESS_SIDE", 3000),
            max_concurrency=max(1, _int("OCR_SERVICE_MAX_CONCURRENCY", 1)),
            queue_timeout_s=_float("OCR_SERVICE_QUEUE_TIMEOUT_S", 60.0),
            auto_threshold=_float("OCR_SERVICE_AUTO_THRESHOLD", 0.85),
            min_line_score=_float("OCR_SERVICE_MIN_LINE_SCORE", 0.0),
            use_doc_orientation=_bool("OCR_SERVICE_USE_DOC_ORIENTATION", False),
            device=os.environ.get("OCR_SERVICE_DEVICE") or None,
            enable_mkldnn=_bool("OCR_SERVICE_ENABLE_MKLDNN", False),
            cpu_threads=_int("OCR_SERVICE_CPU_THREADS", 0) or None,
        )