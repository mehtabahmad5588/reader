from __future__ import annotations

import logging
import threading
from typing import Literal, Optional

from fastapi import Depends, FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .config import Settings
from .engine import OcrEngine, PaddleOcrEngine
from .errors import ServiceError
from .pipeline import run_ocr
from .schemas import OcrResponse
from .security import make_api_key_check

log = logging.getLogger("ocr_service")

Language = Literal["auto", "en", "ur", "ps", "mixed"]
Preprocess = Literal["none", "auto", "enhance"]


def create_app(engine: Optional[OcrEngine] = None, settings: Optional[Settings] = None) -> FastAPI:
    settings = settings or Settings.from_env()
    engine = engine or PaddleOcrEngine(settings)
    gate = threading.BoundedSemaphore(settings.max_concurrency)
    verify_key = make_api_key_check(settings.api_key)

    app = FastAPI(title="Textbook OCR service", version="1.0.0", docs_url=None, redoc_url=None, openapi_url=None)

    @app.exception_handler(ServiceError)
    async def service_error_handler(_: Request, error: ServiceError) -> JSONResponse:
        return JSONResponse(status_code=error.status,
                            content={"error": {"code": error.code, "message": error.message}})

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, error: RequestValidationError) -> JSONResponse:
        return JSONResponse(status_code=422,
                            content={"error": {"code": "INVALID_REQUEST",
                                               "message": "Unsupported language or preprocess value."}})

    @app.exception_handler(Exception)
    async def unexpected_error_handler(_: Request, error: Exception) -> JSONResponse:
        log.error("ocr_failed error_type=%s", type(error).__name__, exc_info=error)
        return JSONResponse(status_code=500,
                            content={"error": {"code": "OCR_FAILED", "message": "Text extraction failed."}})

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "provider": engine.provider, "loaded_profiles": engine.loaded_profiles()}

    def guarded_run(data: bytes, language: str, preprocess: str) -> OcrResponse:
        if not gate.acquire(timeout=settings.queue_timeout_s):
            raise ServiceError(503, "SERVICE_BUSY", "The OCR service is busy. Please retry shortly.")
        try:
            return run_ocr(data, language, preprocess, engine, settings)
        finally:
            gate.release()

    @app.post("/v1/ocr", response_model=OcrResponse, dependencies=[Depends(verify_key)])
    async def ocr(request: Request, language: Language = "auto", preprocess: Preprocess = "auto") -> OcrResponse:
        declared = request.headers.get("content-length", "")
        if declared.isdigit() and int(declared) > settings.max_image_bytes:
            raise ServiceError(413, "IMAGE_TOO_LARGE", "The image file is too large.")
        body = await request.body()
        if len(body) > settings.max_image_bytes:
            raise ServiceError(413, "IMAGE_TOO_LARGE", "The image file is too large.")
        return await run_in_threadpool(guarded_run, body, language, preprocess)

    return app