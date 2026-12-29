from __future__ import annotations

from typing import Callable, List, Optional

import numpy as np

from app.engine import EngineDetails
from app.layout import RawLine


def line(text: str, x1: float, y1: float, x2: float, y2: float, score: float = 0.95) -> RawLine:
    return RawLine(text=text, score=score, polygon=[[x1, y1], [x2, y1], [x2, y2], [x1, y2]])


class FakeEngine:
    provider = "fake"

    def __init__(self, hook: Optional[Callable[[np.ndarray, str], List[RawLine]]] = None) -> None:
        self.calls: List[str] = []
        self._hook = hook or (lambda image, profile: [line("hello", 10, 10, 200, 40)])

    def recognize(self, bgr: np.ndarray, profile: str) -> List[RawLine]:
        self.calls.append(profile)
        return self._hook(bgr, profile)

    def info(self, profile: str) -> EngineDetails:
        return EngineDetails("fake", "0.0", "fake-det", f"fake-rec-{profile}")

    def loaded_profiles(self) -> List[str]:
        return sorted(set(self.calls))

    def warm_up(self) -> None:
        pass