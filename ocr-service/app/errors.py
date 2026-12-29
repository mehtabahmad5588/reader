from __future__ import annotations


class ServiceError(Exception):
    """An expected failure that is reported to the caller as {"error": {"code", "message"}}."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message