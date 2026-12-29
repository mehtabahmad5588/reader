"""Renders English, Urdu, Pashto and mixed sample pages (with ground-truth .txt files) for OCR validation.

    python -m tools.make_samples                 # clean pages
    python -m tools.make_samples --degrade       # phone-photo style: slight rotation, blur, JPEG, grey paper
    python -m tools.make_samples --font "C:/path/NotoNaskhArabic-Regular.ttf"

These are synthetic pages, useful for a first check. They do NOT replace testing on real textbook photos.
"""
from __future__ import annotations

import argparse
import io
import random
from pathlib import Path
from typing import Dict, List, Optional

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

SAMPLES: Dict[str, List[List[str]]] = {
    "en": [
        ["The water cycle", "Water rises from the sea as vapour.", "It forms clouds and falls as rain.",
         "Rivers carry the water back to the sea."],
        ["Our school garden", "Ali and Sara plant seeds in spring.", "The plants need sunlight and water.",
         "In summer the garden is full of flowers."],
    ],
    "ur": [
        ["یہ ایک کتاب ہے۔", "میں روز اسکول جاتا ہوں۔", "ٹھنڈا پانی ڈبے میں ہے۔", "بچے باغ میں کھیل رہے ہیں۔"],
        ["پانی کا چکر", "سمندر سے پانی بھاپ بن کر اٹھتا ہے۔", "بادل بنتے ہیں اور بارش ہوتی ہے۔",
         "دریا پانی کو واپس سمندر تک لے جاتے ہیں۔"],
    ],
    "ps": [
        ["دا یوه کتاب ده.", "زه ښوونځي ته ځم.", "ما ډېره ښه ورځ تېره کړه.", "د ټولګي ماشومان لوستل کوي."],
        ["ښوونکۍ په ټولګي کې ده.", "څلور ماشومان ګرم چای څښي.", "موږ ټول په ښوونځي کې زده کړه کوو."],
    ],
    "mixed": [
        ["آج ہم Science کی کتاب پڑھیں گے۔", "Page 12 پر پانی کا چکر ہے۔", "Water Cycle کا مطلب پانی کا چکر ہے۔"],
        ["زه Computer ټولګي ته ځم.", "Lesson 5 کې ښوونکۍ ښه کتاب لوستل."],
    ],
}
RTL_LANGUAGES = {"ur", "ps", "mixed"}
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerif.ttf",
    "C:/Windows/Fonts/NotoNaskhArabic-Regular.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/tahoma.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def missing_glyphs(font_path: str, text: str) -> List[str]:
    cmap = TTFont(font_path, fontNumber=0).getBestCmap()
    return sorted({c for c in text if not c.isspace() and ord(c) not in cmap})


def pick_font(explicit: Optional[str], text: str) -> Optional[str]:
    """First installed font that has every glyph in `text`, or None."""
    for path in ([explicit] if explicit else FONT_CANDIDATES):
        if path and Path(path).exists() and not missing_glyphs(path, text):
            return path
    return None


def draw_line(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, y: int, width: int,
              margin: int, rtl: bool, language: str) -> None:
    if features.check("raqm"):
        options = {"direction": "rtl" if rtl else "ltr", "language": language}
        left, _, right, _ = draw.textbbox((0, 0), text, font=font, **options)
        x = width - margin - right if rtl else margin - left
        draw.text((x, y), text, font=font, fill=(20, 20, 20), **options)
        return
    from arabic_reshaper import reshape  # fallback when Pillow has no Raqm layout engine

    try:
        from bidi import get_display
    except ImportError:  # pragma: no cover
        from bidi.algorithm import get_display
    shaped = get_display(reshape(text)) if rtl else text
    left, _, right, _ = draw.textbbox((0, 0), shaped, font=font)
    draw.text((width - margin - right if rtl else margin - left, y), shaped, font=font, fill=(20, 20, 20))


def render(lines: List[str], font_path: str, rtl: bool, language: str, degrade: bool, rng: random.Random) -> Image.Image:
    size, width, margin = 44, 1200, 70
    font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM
                              if features.check("raqm") else ImageFont.Layout.BASIC)
    step = int(size * 1.7)
    image = Image.new("RGB", (width, margin * 2 + step * len(lines)), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    for index, text in enumerate(lines):
        draw_line(draw, text, font, margin + index * step, width, margin, rtl, language)

    if degrade:
        paper = Image.new("RGB", image.size, (222, 218, 205))
        image = Image.blend(paper, image, 0.88).rotate(rng.uniform(-2.5, 2.5), expand=True,
                                                         fillcolor=(200, 196, 185), resample=Image.BICUBIC)
        image = image.filter(ImageFilter.GaussianBlur(0.9))
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="tests/samples")
    parser.add_argument("--font")
    parser.add_argument("--degrade", action="store_true")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    print(f"native RTL shaping (Raqm): {features.check('raqm')}")
    skipped = []
    for language, pages in SAMPLES.items():
        needed = "".join("".join(page) for page in pages)
        font_path = pick_font(args.font, needed)
        if font_path is None:
            skipped.append(language)
            print(f"SKIPPED {language}: no installed font has every letter used. "
                  f"Download 'Noto Naskh Arabic' / 'FreeSerif' and pass --font <path-to-ttf>.")
            continue
        folder = Path(args.out) / language
        folder.mkdir(parents=True, exist_ok=True)
        shaping_language = language if language in ("en", "ps") else "ur"
        for index, lines in enumerate(pages, start=1):
            suffix = "_photo" if args.degrade else ""
            stem = folder / f"sample_{index:02d}{suffix}"
            image = render(lines, font_path, language in RTL_LANGUAGES, shaping_language, args.degrade, rng)
            if args.degrade:
                buffer = io.BytesIO()
                image.save(buffer, format="JPEG", quality=55)
                stem.with_suffix(".jpg").write_bytes(buffer.getvalue())
            else:
                image.save(stem.with_suffix(".png"))
            stem.with_suffix(".txt").write_text("\n".join(lines), encoding="utf-8")
            print(f"wrote {stem}  (font: {Path(font_path).name})")
    if skipped:
        raise SystemExit(f"Samples were not created for: {', '.join(skipped)}")


if __name__ == "__main__":
    main()