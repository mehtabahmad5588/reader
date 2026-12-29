from __future__ import annotations

import importlib.metadata
import logging
import threading
from dataclasses import dataclass
from typing import Dict, List, Protocol

import numpy as np

from .config import Settings
from .errors import ServiceError
from .layout import RawLine

log = logging.getLogger("ocr_service")


@dataclass(frozen=True)
class EngineDetails:
    provider: str
    version: str
    detection_model: str
    recognition_model: str


@dataclass(frozen=True)
class Profile:
    detection_model: str
    recognition_model: str


# "latin": English. "arabic": Urdu, Pashto and English in one model (its dictionary covers all Urdu and
# Pashto letters plus Latin letters and digits).
PROFILES: Dict[str, Profile] = {
    "latin": Profile("PP-OCRv5_server_det", "en_PP-OCRv5_mobile_rec"),
    "arabic": Profile("PP-OCRv5_server_det", "arabic_PP-OCRv5_mobile_rec"),
}

PROFILE_FOR_LANGUAGE: Dict[str, str] = {
    "en": "latin",
    "ur": "arabic",
    "ps": "arabic",
    "mixed": "arabic",
    "auto": "arabic",
}


class OcrEngine(Protocol):
    """Contract every OCR engine fulfils; the pipeline never imports PaddleOCR directly."""

    provider: str

    def recognize(self, bgr: np.ndarray, profile: str) -> List[RawLine]: ...

    def info(self, profile: str) -> EngineDetails: ...

    def loaded_profiles(self) -> List[str]: ...

    def warm_up(self) -> None: ...


class PaddleOcrEngine:
    provider = "paddleocr"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._models: Dict[str, object] = {}
        self._load_lock = threading.Lock()
        self._run_locks = {name: threading.Lock() for name in PROFILES}

    def _model(self, profile: str):
        with self._load_lock:
            if profile not in self._models:
                try:
                    from paddleocr import PaddleOCR  # imported lazily: it is slow and optional for tests
                except ImportError as error:
                    raise ServiceError(503, "ENGINE_UNAVAILABLE",
                                       "PaddleOCR is not installed on the OCR service.") from error

                spec = PROFILES[profile]
                options = dict(
                    text_detection_model_name=spec.detection_model,
                    text_recognition_model_name=spec.recognition_model,
                    use_doc_orientation_classify=self._settings.use_doc_orientation,
                    use_doc_unwarping=False,
                    use_textline_orientation=False,
                    text_rec_score_thresh=self._settings.min_line_score,
                    # oneDNN crashes some Paddle 3.x CPU builds on Windows, so it is opt-in.
                    enable_mkldnn=self._settings.enable_mkldnn,
                )
                if self._settings.cpu_threads:
                    options["cpu_threads"] = self._settings.cpu_threads
                if self._settings.device:
                    options["device"] = self._settings.device
                try:
                    self._models[profile] = PaddleOCR(**options)
                except Exception as error:  # download or load failure
                    log.error("model_load_failed profile=%s error_type=%s", profile, type(error).__name__,
                              exc_info=error)
                    raise ServiceError(503, "MODEL_UNAVAILABLE",
                                       "The OCR models could not be loaded. Run python -m tools.warmup.") from error
            return self._models[profile]

    def recognize(self, bgr: np.ndarray, profile: str) -> List[RawLine]:
        model = self._model(profile)
        with self._run_locks[profile]:
            results = model.predict(bgr)

        lines: List[RawLine] = []
        for result in results:
            for text, score, polygon in zip(result["rec_texts"], result["rec_scores"], result["rec_polys"]):
                if text and text.strip():
                    points = [[float(x), float(y)] for x, y in np.asarray(polygon).reshape(-1, 2)]
                    lines.append(RawLine(text=text, score=float(score), polygon=points))
        return lines

    def info(self, profile: str) -> EngineDetails:
        spec = PROFILES[profile]
        return EngineDetails(self.provider, importlib.metadata.version("paddleocr"),
                             spec.detection_model, spec.recognition_model)

    def loaded_profiles(self) -> List[str]:
        return sorted(self._models)

    def warm_up(self) -> None:
        for profile in PROFILES:
            self._model(profile)