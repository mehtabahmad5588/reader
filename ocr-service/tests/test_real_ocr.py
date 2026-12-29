"""Real PaddleOCR checks. Skipped unless OCR_REAL_TESTS=1 (they need the models, which download on first use).

    python -m tools.make_samples
    $env:OCR_REAL_TESTS = "1"
    python -m pytest tests/test_real_ocr.py -s

The limits below are first gates for CLEAN SYNTHETIC pages, not guarantees for phone photos of real textbooks.
Override one with e.g. OCR_MAX_CER_PS=0.5.
"""
import os
import statistics
from pathlib import Path

import pytest

from app.config import Settings
from tools.validate_ocr import evaluate

pytestmark = pytest.mark.skipif(os.environ.get("OCR_REAL_TESTS") != "1",
                                reason="set OCR_REAL_TESTS=1 to run real OCR (needs PaddleOCR and its models)")

SAMPLES = Path(__file__).parent / "samples"
DEFAULT_LIMITS = {"en": 0.15, "ur": 0.35, "ps": 0.40, "mixed": 0.45}


@pytest.fixture(scope="module")
def runtime():
    from app.engine import PaddleOcrEngine

    settings = Settings(api_key="real-test-real-test-real-test-1234")
    return PaddleOcrEngine(settings), settings


@pytest.mark.parametrize("language", ["en", "ur", "ps", "mixed"])
def test_language_recognition_quality(language, runtime):
    engine, settings = runtime
    rows = evaluate(SAMPLES, [language], ["auto"], engine, settings)
    if not rows:
        pytest.skip("no samples found; run: python -m tools.make_samples")

    mean_cer = statistics.mean(row["cer"] for row in rows)
    limit = float(os.environ.get(f"OCR_MAX_CER_{language.upper()}", DEFAULT_LIMITS[language]))
    print(f"\n{language}: mean CER {mean_cer:.3f} over {len(rows)} page(s) (limit {limit})")
    assert mean_cer <= limit, f"{language} CER {mean_cer:.3f} is above {limit}"

    if language == "ps":
        recall = statistics.mean(row["special_letter_recall"] for row in rows)
        print(f"ps: Pashto-specific letters recovered: {recall:.0%}")
        assert recall >= 0.6, "Pashto-specific letters are being replaced by look-alike letters"