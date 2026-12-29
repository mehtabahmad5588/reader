import sys
import types

import pytest

from app.config import Settings
from app.engine import PROFILES, PaddleOcrEngine
from app.errors import ServiceError

# Argument names PaddleOCR 3.8.0 accepts (read from its source: explicit parameters + _common_args.py).
ACCEPTED = {
    "text_detection_model_name", "text_recognition_model_name", "use_doc_orientation_classify",
    "use_doc_unwarping", "use_textline_orientation", "text_rec_score_thresh",
    "device", "engine", "engine_config", "enable_hpi", "use_tensorrt", "precision",
    "enable_mkldnn", "mkldnn_cache_capacity", "cpu_threads", "enable_cinn",
}


def install_fake_paddleocr(monkeypatch, behaviour):
    module = types.ModuleType("paddleocr")
    captured = {}

    class PaddleOCR:
        def __init__(self, **kwargs):
            captured.update(kwargs)
            behaviour(kwargs)

    module.PaddleOCR = PaddleOCR
    monkeypatch.setitem(sys.modules, "paddleocr", module)
    return captured


def test_constructor_arguments_are_valid_and_oneDNN_is_off_by_default(monkeypatch):
    captured = install_fake_paddleocr(monkeypatch, lambda kwargs: None)
    engine = PaddleOcrEngine(Settings(api_key="k" * 32))
    engine._model("arabic")
    assert set(captured) <= ACCEPTED
    assert captured["enable_mkldnn"] is False
    assert captured["text_recognition_model_name"] == PROFILES["arabic"].recognition_model


def test_settings_can_enable_mkldnn_and_limit_threads(monkeypatch):
    captured = install_fake_paddleocr(monkeypatch, lambda kwargs: None)
    PaddleOcrEngine(Settings(api_key="k" * 32, enable_mkldnn=True, cpu_threads=4))._model("latin")
    assert captured["enable_mkldnn"] is True and captured["cpu_threads"] == 4


def test_model_load_failure_becomes_a_503(monkeypatch):
    def fail(kwargs):
        raise RuntimeError("download failed")

    install_fake_paddleocr(monkeypatch, fail)
    with pytest.raises(ServiceError) as error:
        PaddleOcrEngine(Settings(api_key="k" * 32))._model("arabic")
    assert error.value.status == 503 and error.value.code == "MODEL_UNAVAILABLE"