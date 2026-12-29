# Textbook OCR service

A small FastAPI service that wraps PaddleOCR. The Spring Boot backend calls it over HTTP; nothing else should.

## API

All calls need the header `X-OCR-Service-Key: <OCR_SERVICE_API_KEY>`. Bind to `127.0.0.1` (the default command does).

`GET /health` (no key) returns `{"status":"ok","provider":"paddleocr","loaded_profiles":[...]}`.

`POST /v1/ocr?language=auto|en|ur|ps|mixed&preprocess=none|auto|enhance`
Body: the raw image bytes (JPEG, PNG or WebP). Response:

| field | meaning |
|---|---|
| `text` | full text, paragraphs separated by a blank line, stored in logical reading order |
| `confidence` | mean line confidence weighted by characters, or null if no text |
| `language_requested` / `language_detected` | what was asked for, and `en`, `ur`, `ps`, `ar`, `mixed` or `unknown` from the recognised characters |
| `direction` | `ltr` or `rtl` |
| `blocks[]` | `order`, `role` (`heading` or `paragraph`, heuristic), `text`, `confidence`, `direction`, `bbox`, `lines[]` |
| `image` | format, original and processed size, whether EXIF rotation was fixed |
| `preprocessing` | requested mode, steps applied, selected variant and every variant tried with its quality |
| `engine` | provider, version, detection and recognition model names |
| `timings_ms` | decode, recognize, layout, total |

Bounding boxes are in the coordinates of the processed image (`image.processed_width/height`).

Errors are `{"error": {"code", "message"}}`:

| status | code |
|---|---|
| 400 | `INVALID_IMAGE`, `IMAGE_TOO_SMALL` |
| 401 | `UNAUTHORIZED` |
| 413 | `IMAGE_TOO_LARGE` |
| 415 | `UNSUPPORTED_FORMAT` |
| 422 | `INVALID_REQUEST` |
| 500 | `OCR_FAILED` |
| 503 | `SERVICE_BUSY`, `ENGINE_UNAVAILABLE`, `MODEL_UNAVAILABLE` |

## Models

| language | detection | recognition |
|---|---|---|
| `en` | PP-OCRv5_server_det | en_PP-OCRv5_mobile_rec |
| `ur`, `ps`, `mixed`, `auto` | PP-OCRv5_server_det | arabic_PP-OCRv5_mobile_rec (Urdu, Pashto and English) |

With `language=auto`, the Arabic-script model runs first; if the result is English the English model is also tried and the better one is kept.

## Install and run (Windows PowerShell)

    py -3.12 -m venv .venv          # Python 3.10 - 3.12
    .\.venv\Scripts\Activate.ps1    # if blocked: Set-ExecutionPolicy -Scope Process Bypass
    python -m pip install --upgrade pip
    pip install -r requirements-paddle.txt
    pip install -r requirements-dev.txt
    python -m tools.warmup          # downloads the models once
    uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8001 --env-file .env

## Tests

    python -m pytest                                  # 38 tests, no models needed
    python -m tools.make_samples
    python -m tools.validate_ocr --compare-preprocessing
    $env:OCR_REAL_TESTS = "1"; python -m pytest tests/test_real_ocr.py -s