import cv2
import numpy as np

from app.preprocess import build_enhanced, correct_perspective


def skewed_page(width=1000, height=800):
    canvas = np.full((height, width, 3), 60, dtype=np.uint8)
    quad = np.array([[150, 100], [850, 160], [800, 700], [100, 640]], dtype=np.int32)
    cv2.fillPoly(canvas, [quad], (245, 245, 245))
    return canvas


def test_enhanced_variant_keeps_a_three_channel_uint8_image_and_reports_steps():
    image = np.full((300, 400, 3), 200, dtype=np.uint8)
    cv2.putText(image, "water cycle", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (60, 60, 60), 2)
    enhanced, steps = build_enhanced(image)
    assert enhanced.shape == image.shape and enhanced.dtype == np.uint8
    assert steps == ["denoise", "contrast_clahe", "sharpen"]


def test_enhancement_increases_contrast_of_a_dull_photo():
    image = np.full((300, 400, 3), 170, dtype=np.uint8)
    cv2.putText(image, "water cycle", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (140, 140, 140), 2)
    enhanced, _ = build_enhanced(image)
    assert enhanced.std() > image.std()


def test_skewed_page_is_flattened():
    flattened, corrected = correct_perspective(skewed_page())
    assert corrected is True
    height, width = flattened.shape[:2]
    assert 600 <= width <= 800 and 500 <= height <= 650
    assert flattened.mean() > 220  # almost only page, the dark background is cut away


def test_full_frame_page_is_left_alone():
    page = np.full((800, 1000, 3), 240, dtype=np.uint8)
    result, corrected = correct_perspective(page)
    assert corrected is False and result is page


def test_photo_without_a_page_outline_is_left_alone():
    noise = np.random.default_rng(1).integers(0, 255, (600, 800, 3), dtype=np.uint8)
    _, corrected = correct_perspective(noise)
    assert corrected is False