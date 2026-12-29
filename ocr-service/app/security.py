from __future__ import annotations

import hmac
from typing import Callable, Optional

from fastapi import Header

from .errors import ServiceError


def make_api_key_check(expected_key: str) -> Callable[..., None]:
    expected = expected_key.encode("utf-8")

    def verify(x_ocr_service_key: Optional[str] = Header(default=None)) -> None:
        provided = (x_ocr_service_key or "").encode("utf-8")
        if not hmac.compare_digest(provided, expected):
            raise ServiceError(401, "UNAUTHORIZED", "Missing or invalid service key.")

    return verify