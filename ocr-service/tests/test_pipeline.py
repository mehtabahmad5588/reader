from app.pipeline import run_ocr
from conftest import make_image
from fakes import FakeEngine, line


def run(engine, settings, language="en", preprocess="auto", data=None):
    return run_ocr(data or make_image(), language, preprocess, engine, settings)


def test_strong_first_pass_never_tries_enhancement(settings):
    engine = FakeEngine(lambda image, profile: [line("good text here", 10, 10, 300, 40, 0.97)])
    result = run(engine, settings)
    assert len(engine.calls) == 1
    assert result.preprocessing.selected_variant == "original"
    assert [v.name for v in result.preprocessing.variants] == ["original"]


def test_weak_first_pass_tries_enhancement_and_keeps_the_better_result(settings):
    calls = {"n": 0}

    def hook(image, profile):
        calls["n"] += 1
        return [line("blurry", 10, 10, 100, 40, 0.5)] if calls["n"] == 1 else [
            line("clear sharp text", 10, 10, 300, 40, 0.95)]

    result = run(FakeEngine(hook), settings)
    assert result.preprocessing.selected_variant == "enhanced"
    assert "contrast_clahe" in result.preprocessing.steps
    assert result.text == "clear sharp text"
    assert len(result.preprocessing.variants) == 2


def test_enhancement_is_discarded_when_it_does_not_help(settings):
    calls = {"n": 0}

    def hook(image, profile):
        calls["n"] += 1
        return [line("first try text", 10, 10, 300, 40, 0.7)] if calls["n"] == 1 else [
            line("worse", 10, 10, 100, 40, 0.4)]

    result = run(FakeEngine(hook), settings)
    assert result.preprocessing.selected_variant == "original"
    assert result.text == "first try text"


def test_preprocess_none_and_enhance_modes(settings):
    weak = FakeEngine(lambda image, profile: [line("weak", 10, 10, 100, 40, 0.3)])
    run(weak, settings, preprocess="none")
    assert len(weak.calls) == 1

    forced = FakeEngine()
    result = run(forced, settings, preprocess="enhance")
    assert len(forced.calls) == 1 and result.preprocessing.selected_variant == "enhanced"


def test_auto_language_reruns_with_the_english_model_for_english_pages(settings):
    engine = FakeEngine(lambda image, profile: [line("The water cycle explained", 10, 10, 500, 40, 0.95)])
    result = run(engine, settings, language="auto")
    assert engine.calls == ["arabic", "latin"]
    assert result.language_detected == "en"
    assert result.engine.recognition_model == "fake-rec-latin"


def test_auto_language_keeps_arabic_script_pages_on_the_arabic_model(settings):
    engine = FakeEngine(lambda image, profile: [line("زه ښوونځي ته ځم", 10, 10, 500, 40, 0.95)])
    result = run(engine, settings, language="auto")
    assert engine.calls == ["arabic"]
    assert result.language_detected == "ps" and result.direction == "rtl"


def test_language_selects_the_model_profile(settings):
    for language, profile in (("en", "latin"), ("ur", "arabic"), ("ps", "arabic"), ("mixed", "arabic")):
        engine = FakeEngine()
        run(engine, settings, language=language, preprocess="none")
        assert engine.calls == [profile], language


def test_page_without_text_returns_an_empty_result(settings):
    result = run(FakeEngine(lambda image, profile: []), settings, preprocess="none")
    assert result.text == "" and result.confidence is None and result.blocks == []
    assert result.language_detected == "unknown"