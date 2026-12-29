"""Conservative image enhancement for phone photos of textbook pages.

Enhancement is never applied blindly: the pipeline OCRs the untouched image first and only tries this variant
when the first result looks weak, then keeps whichever variant produced the better result.
"""
from __future__ import annotations

from typing import List, Tuple

import cv2
import numpy as np


def _order_points(points: np.ndarray) -> np.ndarray:
    ordered = np.zeros((4, 2), dtype="float32")
    sums = points.sum(axis=1)
    diffs = np.diff(points, axis=1).ravel()
    ordered[0] = points[np.argmin(sums)]   # top-left
    ordered[2] = points[np.argmax(sums)]   # bottom-right
    ordered[1] = points[np.argmin(diffs)]  # top-right
    ordered[3] = points[np.argmax(diffs)]  # bottom-left
    return ordered


def correct_perspective(bgr: np.ndarray) -> Tuple[np.ndarray, bool]:
    """Flattens the page when a single clear four-corner page outline is found; otherwise returns the input."""
    height, width = bgr.shape[:2]
    scale = 800.0 / max(height, width) if max(height, width) > 800 else 1.0
    small = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else bgr

    gray = cv2.GaussianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    edges = cv2.dilate(cv2.Canny(gray, 50, 150), np.ones((3, 3), np.uint8), iterations=2)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    total_area = small.shape[0] * small.shape[1]
    best, best_area = None, 0.0
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 0.35 * total_area:
            continue
        approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
        if len(approx) == 4 and cv2.isContourConvex(approx) and area > best_area:
            best, best_area = approx, area

    if best is None or best_area > 0.98 * total_area:
        return bgr, False

    quad = _order_points(best.reshape(4, 2).astype("float32") / scale)
    top_left, top_right, bottom_right, bottom_left = quad
    out_width = int(max(np.linalg.norm(bottom_right - bottom_left), np.linalg.norm(top_right - top_left)))
    out_height = int(max(np.linalg.norm(top_right - bottom_right), np.linalg.norm(top_left - bottom_left)))
    if out_width < 200 or out_height < 200 or not 0.4 <= out_width / out_height <= 2.5:
        return bgr, False

    target = np.array([[0, 0], [out_width - 1, 0], [out_width - 1, out_height - 1], [0, out_height - 1]],
                      dtype="float32")
    matrix = cv2.getPerspectiveTransform(quad, target)
    return cv2.warpPerspective(bgr, matrix, (out_width, out_height), flags=cv2.INTER_CUBIC), True


def build_enhanced(bgr: np.ndarray) -> Tuple[np.ndarray, List[str]]:
    steps: List[str] = []
    image, corrected = correct_perspective(bgr)
    if corrected:
        steps.append("perspective_correction")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 5, 40, 40)
    steps.append("denoise")
    gray = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    steps.append("contrast_clahe")
    blurred = cv2.GaussianBlur(gray, (0, 0), 1.2)
    gray = cv2.addWeighted(gray, 1.6, blurred, -0.6, 0)
    steps.append("sharpen")
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), steps