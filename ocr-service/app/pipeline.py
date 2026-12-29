from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import List, Optional

import numpy as np

from .config import Settings
from .engine import PROFILE_FOR_LANGUAGE, OcrEngine
from .imaging import load_image
from .layout import RawLine, build_blocks, detect_language, dominant_direction
from .preprocess import build_enhanced
from .schemas import BlockOut, EngineInfo, ImageInfo, LineOut, OcrResponse, PreprocessingInfo, VariantInfo

log = logging.getLogger("ocr_service")

_ENHANCED_MUST_BEAT_BY = 1.03   # an enhanced copy replaces the original only if clearly better
_LATIN_RERUN_TOLERANCE = 0.95   # for pages detected as English, the English model wins unless clearly worse


@dataclass
class Candidate:
    variant: str
    profile: str
    image: np.ndarray
    lines: List[RawLine]
    steps: List[str]

    @property
    def characters(self) -> int:
        return sum(len(line.text.strip()) for line in self.lines)

    @property
    def quality(self) -> float:
        """Confidence-weighted amount of recognised text: rewards both more text and higher confidence."""
        return sum(line.score * len(line.text.strip()) for line in self.lines)

    @property
    def mean_confidence(self) -> Optional[float]:
        return self.quality / self.characters if self.characters else None


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


def run_ocr(data: bytes, language: str, preprocess: str, engine: OcrEngine, settings: Settings) -> OcrResponse:
    started = time.perf_counter()
    timings = {}

    stage = time.perf_counter()
    loaded = load_image(data, settings)
    timings["decode"] = _ms(stage)

    base_steps = (["exif_transpose"] if loaded.orientation_corrected else []) + (
        ["downscale"] if loaded.downscaled else [])
    profile = PROFILE_FOR_LANGUAGE[language]
    candidates: List[Candidate] = []

    def recognize(variant: str, image: np.ndarray, which: str, steps: List[str]) -> Candidate:
        candidate = Candidate(variant, which, image, engine.recognize(image, which), steps)
        candidates.append(candidate)
        return candidate

    stage = time.perf_counter()
    if preprocess == "enhance":
        enhanced, steps = build_enhanced(loaded.bgr)
        best = recognize("enhanced", enhanced, profile, base_steps + steps)
    else:
        best = recognize("original", loaded.bgr, profile, base_steps)
        weak = best.characters == 0 or (best.mean_confidence or 0.0) < settings.auto_threshold
        if preprocess == "auto" and weak:
            enhanced, steps = build_enhanced(loaded.bgr)
            second = recognize("enhanced", enhanced, profile, base_steps + steps)
            if second.quality > best.quality * _ENHANCED_MUST_BEAT_BY:
                best = second

    if language == "auto" and best.profile != "latin" and \
            detect_language(" ".join(line.text for line in best.lines)) == "en":
        english = recognize(best.variant, best.image, "latin", best.steps)
        if english.quality >= best.quality * _LATIN_RERUN_TOLERANCE:
            best = english
    timings["recognize"] = _ms(stage)

    stage = time.perf_counter()
    forced = {"en": "ltr", "ur": "rtl", "ps": "rtl"}.get(language)
    blocks = build_blocks(best.lines, float(best.image.shape[1]), forced)
    text = "\n\n".join(block.text for block in blocks)
    timings["layout"] = _ms(stage)
    timings["total"] = _ms(started)

    detected = detect_language(text)
    log.info("ocr_completed language=%s detected=%s variant=%s profile=%s lines=%d total_ms=%d",
             language, detected, best.variant, best.profile, len(best.lines), timings["total"])

    details = engine.info(best.profile)
    return OcrResponse(
        text=text,
        confidence=best.mean_confidence,
        language_requested=language,
        language_detected=detected,
        direction=forced or dominant_direction(text, "ltr"),
        blocks=[
            BlockOut(
                order=block.order,
                role=block.role,  # type: ignore[arg-type]
                text=block.text,
                confidence=block.confidence,
                direction=block.direction,  # type: ignore[arg-type]
                bbox=[round(v, 1) for v in block.bbox],
                lines=[
                    LineOut(text=row.text, confidence=row.score,
                            bbox=[round(row.x1, 1), round(row.y1, 1), round(row.x2, 1), round(row.y2, 1)])
                    for row in block.rows
                ],
            )
            for block in blocks
        ],
        image=ImageInfo(
            format=loaded.format,
            original_width=loaded.original_size[0],
            original_height=loaded.original_size[1],
            processed_width=int(best.image.shape[1]),
            processed_height=int(best.image.shape[0]),
            orientation_corrected=loaded.orientation_corrected,
        ),
        preprocessing=PreprocessingInfo(
            requested=preprocess,
            steps=best.steps,
            selected_variant=best.variant,
            variants=[VariantInfo(name=c.variant, profile=c.profile, confidence=c.mean_confidence,
                                  characters=c.characters, quality=round(c.quality, 3)) for c in candidates],
        ),
        engine=EngineInfo(provider=details.provider, version=details.version,
                          detection_model=details.detection_model, recognition_model=details.recognition_model),
        timings_ms=timings,
    )