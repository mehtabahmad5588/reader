import io
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402

API_KEY = "test-key-test-key-test-key-1234"


@pytest.fixture
def settings():
    return Settings(api_key=API_KEY, max_image_bytes=2 * 1024 * 1024, queue_timeout_s=0.3)


def make_image(width=400, height=300, fmt="PNG", color=(255, 255, 255), exif_orientation=None) -> bytes:
    image = Image.new("RGB", (width, height), color)
    ImageDraw.Draw(image).text((20, 20), "textbook page", fill=(0, 0, 0))
    buffer = io.BytesIO()
    if exif_orientation is not None:
        exif = Image.Exif()
        exif[0x0112] = exif_orientation
        image.save(buffer, format=fmt, exif=exif)
    else:
        image.save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.fixture
def png_bytes():
    return make_image()


@pytest.fixture
def make_client(settings):
    from fastapi.testclient import TestClient

    def factory(engine, custom_settings=None):
        return TestClient(create_app(engine=engine, settings=custom_settings or settings),
                          raise_server_exceptions=False)

    return factory


@pytest.fixture
def auth():
    return {"X-OCR-Service-Key": API_KEY}