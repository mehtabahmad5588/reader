from pathlib import Path

from PIL import Image

from app.config import Settings
from fakes import FakeEngine, line
from tools.validate_ocr import evaluate, summarise


def test_validation_tool_scores_pages_against_ground_truth(tmp_path: Path):
    folder = tmp_path / "ur"
    folder.mkdir()
    Image.new("RGB", (400, 300), "white").save(folder / "page.png")
    (folder / "page.txt").write_text("زه ښوونځي ته ځم", encoding="utf-8")

    perfect = FakeEngine(lambda image, profile: [line("زه ښوونځي ته ځم", 10, 10, 300, 40)])
    settings = Settings(api_key="k" * 32)
    rows = evaluate(tmp_path, ["ur", "ps"], ["none"], perfect, settings)

    assert len(rows) == 1 and rows[0]["cer"] == 0.0
    assert summarise(rows)[0]["pages"] == 1

    look_alike = FakeEngine(lambda image, profile: [line("زه سوونجي ته جم", 10, 10, 300, 40)])
    bad = evaluate(tmp_path, ["ur"], ["none"], look_alike, settings)[0]
    assert bad["cer"] > 0.1



def test_html_report_shows_text_with_the_right_direction_and_escapes_markup(tmp_path: Path):
    from tools.validate_ocr import write_html_report

    folder = tmp_path / "ps"
    folder.mkdir()
    Image.new("RGB", (400, 300), "white").save(folder / "page.png")
    (folder / "page.txt").write_text("زه ښوونځي ته ځم <b>", encoding="utf-8")

    engine = FakeEngine(lambda image, profile: [line("زه ښوونځي ته ځم <b>", 10, 10, 300, 40)])
    rows = evaluate(tmp_path, ["ps"], ["auto"], engine, Settings(api_key="k" * 32))
    report = tmp_path / "report.html"
    write_html_report(rows, report, tmp_path)

    html = report.read_text(encoding="utf-8")
    assert "dir='rtl'" in html and "ښوونځي" in html
    assert "&lt;b&gt;" in html and "<b>" not in html.split("<pre")[1]