from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Tuple

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from .config import Settings
from .errors import ServiceError

SUPPORTED_FORMATS = {"JPEG", "PNG", "WEBP"}


@dataclass
class LoadedImage:
    bgr: np.ndarray
    format: str
    original_size: Tuple[int, int]
    orientation_corrected: bool
    downscaled: bool


def load_image(data: bytes, settings: Settings) -> LoadedImage:
    if not data:
        raise ServiceError(400, "INVALID_IMAGE", "The request body is empty.")
    if len(data) > settings.max_image_bytes:
        raise ServiceError(413, "IMAGE_TOO_LARGE", "The image file is too large.")

    try:
        with Image.open(io.BytesIO(data)) as image:
            image_format = image.format or ""
            if image_format not in SUPPORTED_FORMATS:
                raise ServiceError(415, "UNSUPPORTED_FORMAT", "Only JPEG, PNG and WebP images are supported.")

            width, height = image.size
            if min(width, height) < settings.min_side:
                raise ServiceError(400, "IMAGE_TOO_SMALL", "The image is too small to contain readable text.")
            if width * height > settings.max_pixels:
                raise ServiceError(413, "IMAGE_TOO_LARGE", "The image resolution is too large.")

            image.load()  # decodes every pixel: truncated or corrupt files fail here
            orientation = image.getexif().get(0x0112, 1)
            upright = ImageOps.exif_transpose(image)
            rgb = _to_rgb(upright)
    except ServiceError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise ServiceError(400, "INVALID_IMAGE", "The file is not a readable image.") from error

    downscaled = False
    longest = max(rgb.size)
    if longest > settings.max_process_side:
        scale = settings.max_process_side / longest
        rgb = rgb.resize((max(1, round(rgb.width * scale)), max(1, round(rgb.height * scale))), Image.LANCZOS)
        downscaled = True

    bgr = np.ascontiguousarray(np.asarray(rgb)[:, :, ::-1])
    return LoadedImage(bgr, image_format, (width, height), orientation not in (1, 0), downscaled)


def _to_rgb(image: Image.Image) -> Image.Image:
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        rgba = image.convert("RGBA")
        background = Image.new("RGB", rgba.size, (255, 255, 255))
        background.paste(rgba, mask=rgba.split()[-1])
        return background
    return image.convert("RGB")