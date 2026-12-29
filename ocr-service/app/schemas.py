from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel


class LineOut(BaseModel):
    text: str
    confidence: float
    bbox: List[float]


class BlockOut(BaseModel):
    order: int
    role: Literal["heading", "paragraph"]
    text: str
    confidence: float
    direction: Literal["ltr", "rtl"]
    bbox: List[float]
    lines: List[LineOut]


class ImageInfo(BaseModel):
    format: str
    original_width: int
    original_height: int
    processed_width: int
    processed_height: int
    orientation_corrected: bool


class VariantInfo(BaseModel):
    name: str
    profile: str
    confidence: Optional[float]
    characters: int
    quality: float


class PreprocessingInfo(BaseModel):
    requested: str
    steps: List[str]
    selected_variant: str
    variants: List[VariantInfo]


class EngineInfo(BaseModel):
    provider: str
    version: str
    detection_model: str
    recognition_model: str


class OcrResponse(BaseModel):
    text: str
    confidence: Optional[float]
    language_requested: str
    language_detected: str
    direction: Literal["ltr", "rtl"]
    blocks: List[BlockOut]
    image: ImageInfo
    preprocessing: PreprocessingInfo
    engine: EngineInfo
    timings_ms: Dict[str, int]