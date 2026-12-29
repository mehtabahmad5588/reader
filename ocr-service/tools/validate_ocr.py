"""Measures real OCR quality per language on sample pages that have a ground-truth .txt next to each image.

    python -m tools.make_samples                              # create synthetic pages first (optional)
    python -m tools.validate_ocr                              # auto preprocessing
    python -m tools.validate_ocr --compare-preprocessing      # none vs auto vs enhance
    python -m tools.validate_ocr --samples D:\\my_textbook_photos

Layout: <samples>/<en|ur|ps|mixed>/<name>.png|jpg|webp  +  <name>.txt (the exact text printed on the page).
"""
from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path
from typing import Dict, List

from app.config import Settings
from app.engine import OcrEngine
from app.metrics import PASHTO_LETTERS, URDU_LETTERS, character_error_rate, letter_recall
from app.pipeline import run_ocr

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
SPECIAL_LETTERS = {"ur": URDU_LETTERS, "ps": PASHTO_LETTERS, "mixed": URDU_LETTERS + PASHTO_LETTERS}


def evaluate(samples: Path, languages: List[str], modes: List[str], engine: OcrEngine,
             settings: Settings) -> List[Dict]:
    rows: List[Dict] = []
    for language in languages:
        folder = samples / language
        images = sorted(p for p in folder.glob("*") if p.suffix.lower() in IMAGE_SUFFIXES) if folder.is_dir() else []
        for image in images:
            truth_file = image.with_suffix(".txt")
            if not truth_file.exists():
                continue
            truth = truth_file.read_text(encoding="utf-8")
            for mode in modes:
                started = time.perf_counter()
                result = run_ocr(image.read_bytes(), language, mode, engine, settings)
                rows.append({
                    "language": language,
                    "image": image.name,
                    "preprocess": mode,
                    "cer": round(character_error_rate(truth, result.text), 4),
                    "special_letter_recall": round(letter_recall(truth, result.text, SPECIAL_LETTERS.get(language, "")), 4),
                    "confidence": result.confidence,
                    "detected_language": result.language_detected,
                    "selected_variant": result.preprocessing.selected_variant,
                    "seconds": round(time.perf_counter() - started, 2),
                    "expected": truth,
                    "recognised": result.text,
                })
    return rows


def summarise(rows: List[Dict]) -> List[Dict]:
    groups: Dict[tuple, List[Dict]] = {}
    for row in rows:
        groups.setdefault((row["language"], row["preprocess"]), []).append(row)
    return [{
        "language": language,
        "preprocess": mode,
        "pages": len(items),
        "mean_cer": round(statistics.mean(r["cer"] for r in items), 4),
        "mean_special_letter_recall": round(statistics.mean(r["special_letter_recall"] for r in items), 4),
        "mean_seconds": round(statistics.mean(r["seconds"] for r in items), 2),
    } for (language, mode), items in sorted(groups.items())]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", default="tests/samples")
    parser.add_argument("--languages", nargs="+", default=["en", "ur", "ps", "mixed"])
    parser.add_argument("--compare-preprocessing", action="store_true")
    parser.add_argument("--report", default="reports/ocr_validation.json")
    args = parser.parse_args()

    from app.engine import PaddleOcrEngine  # imported here so --help works without PaddleOCR installed

    settings = Settings(api_key="validation-run-validation-run-1234")
    engine = PaddleOcrEngine(settings)
    modes = ["none", "auto", "enhance"] if args.compare_preprocessing else ["auto"]

    rows = evaluate(Path(args.samples), args.languages, modes, engine, settings)
    if not rows:
        raise SystemExit(f"No images with ground-truth .txt files found under {args.samples}")

    summary = summarise(rows)
    print(f"\n{'language':9} {'preprocess':11} {'pages':>5} {'mean CER':>9} {'special-letter recall':>22} {'sec/page':>9}")
    for item in summary:
        print(f"{item['language']:9} {item['preprocess']:11} {item['pages']:>5} {item['mean_cer']:>9.3f} "
              f"{item['mean_special_letter_recall']:>22.3f} {item['mean_seconds']:>9.2f}")

    print("\nFirst page of each language (expected vs recognised):")
    for language in args.languages:
        first = next((r for r in rows if r["language"] == language), None)
        if first:
            print(f"\n[{language}] {first['image']}  CER={first['cer']}\n--- expected ---\n{first['expected']}"
                  f"\n--- recognised ---\n{first['recognised']}")

    report = Path(args.report)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps({"summary": summary, "pages": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nFull report: {report}")


if __name__ == "__main__":
    main()