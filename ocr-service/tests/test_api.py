import io
import threading

from PIL import Image

from app.config import Settings
from app.errors import ServiceError
from app.main import create_app
from conftest import API_KEY, make_image
from fakes import FakeEngine, line


def post(client, data, headers, params=None):
    return client.post("/v1/ocr", content=data, headers={**headers, "Content-Type": "application/octet-stream"},
                       params=params or {})


def test_health_needs_no_key_and_reports_provider(make_client):
    response = make_client(FakeEngine()).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok" and response.json()["provider"] == "fake"


def test_missing_or_wrong_key_is_rejected(make_client, png_bytes):
    client = make_client(FakeEngine())
    assert post(client, png_bytes, {}).status_code == 401
    assert post(client, png_bytes, {"X-OCR-Service-Key": "wrong"}).status_code == 401


def test_service_refuses_to_start_without_a_strong_key(monkeypatch):
    monkeypatch.setenv("OCR_SERVICE_API_KEY", "short")
    try:
        Settings.from_env()
        assert False, "expected RuntimeError"
    except RuntimeError as error:
        assert "OCR_SERVICE_API_KEY" in str(error)


def test_successful_ocr_returns_structured_result(make_client, png_bytes, auth):
    engine = FakeEngine(lambda image, profile: [line("hello world", 10, 10, 300, 40, 0.97)])
    response = post(make_client(engine), png_bytes, auth, {"language": "en", "preprocess": "none"})
    body = response.json()
    assert response.status_code == 200
    assert body["text"] == "hello world"
    assert body["language_requested"] == "en" and body["language_detected"] == "en"
    assert body["direction"] == "ltr"
    assert body["blocks"][0]["lines"][0]["text"] == "hello world"
    assert body["engine"]["provider"] == "fake"
    assert body["image"]["format"] == "PNG"
    assert body["confidence"] == 0.97


def test_jpeg_and_webp_are_accepted(make_client, auth):
    client = make_client(FakeEngine())
    for fmt in ("JPEG", "WEBP"):
        assert post(client, make_image(fmt=fmt), auth).status_code == 200, fmt


def test_exif_orientation_is_corrected(make_client, auth):
    data = make_image(width=400, height=300, fmt="JPEG", exif_orientation=6)
    body = post(make_client(FakeEngine()), data, auth, {"preprocess": "none"}).json()
    assert body["image"]["orientation_corrected"] is True
    assert (body["image"]["processed_width"], body["image"]["processed_height"]) == (300, 400)


def test_invalid_inputs_are_rejected_with_clear_codes(make_client, auth, png_bytes):
    client = make_client(FakeEngine())

    garbage = post(client, b"definitely not an image", auth)
    assert garbage.status_code == 400 and garbage.json()["error"]["code"] == "INVALID_IMAGE"

    empty = post(client, b"", auth)
    assert empty.status_code == 400

    gif = io.BytesIO()
    Image.new("RGB", (400, 300), "white").save(gif, format="GIF")
    unsupported = post(client, gif.getvalue(), auth)
    assert unsupported.status_code == 415 and unsupported.json()["error"]["code"] == "UNSUPPORTED_FORMAT"

    tiny = post(client, make_image(50, 50), auth)
    assert tiny.status_code == 400 and tiny.json()["error"]["code"] == "IMAGE_TOO_SMALL"

    truncated = post(client, png_bytes[: len(png_bytes) // 2], auth)
    assert truncated.status_code == 400 and truncated.json()["error"]["code"] == "INVALID_IMAGE"


def test_oversized_file_and_resolution_are_rejected(make_client, auth, settings):
    client = make_client(FakeEngine())
    too_big = post(client, b"\x00" * (settings.max_image_bytes + 1), auth)
    assert too_big.status_code == 413 and too_big.json()["error"]["code"] == "IMAGE_TOO_LARGE"

    low_limit = Settings(api_key=API_KEY, max_pixels=100_000)
    over_pixels = post(make_client(FakeEngine(), low_limit), make_image(400, 300), auth)
    assert over_pixels.status_code == 413


def test_invalid_parameters_return_422(make_client, png_bytes, auth):
    response = post(make_client(FakeEngine()), png_bytes, auth, {"language": "klingon"})
    assert response.status_code == 422 and response.json()["error"]["code"] == "INVALID_REQUEST"


def test_engine_failure_is_reported_without_leaking_details(make_client, png_bytes, auth):
    def explode(image, profile):
        raise RuntimeError("secret internal path /opt/models/x")

    response = post(make_client(FakeEngine(explode)), png_bytes, auth)
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "OCR_FAILED"
    assert "secret" not in response.text


def test_busy_service_answers_503_instead_of_queueing_forever(png_bytes, auth, settings):
    from fastapi.testclient import TestClient

    entered, release = threading.Event(), threading.Event()

    def slow(image, profile):
        entered.set()
        release.wait(timeout=5)
        return [line("x", 1, 1, 50, 20)]

    app = create_app(engine=FakeEngine(slow), settings=settings)
    first_result = {}
    worker = threading.Thread(
        target=lambda: first_result.update(r=post(TestClient(app), png_bytes, auth, {"preprocess": "none"})))
    worker.start()
    assert entered.wait(timeout=5)

    second = post(TestClient(app, raise_server_exceptions=False), png_bytes, auth, {"preprocess": "none"})
    release.set()
    worker.join(timeout=5)

    assert second.status_code == 503 and second.json()["error"]["code"] == "SERVICE_BUSY"
    assert first_result["r"].status_code == 200


def test_missing_engine_is_reported_as_503_with_its_own_code(make_client, png_bytes, auth):
    def unavailable(image, profile):
        raise ServiceError(503, "ENGINE_UNAVAILABLE", "PaddleOCR is not installed on the OCR service.")

    response = post(make_client(FakeEngine(unavailable)), png_bytes, auth)
    assert response.status_code == 503 and response.json()["error"]["code"] == "ENGINE_UNAVAILABLE"