"""Reading order, paragraphs, headings and script/language detection for OCR lines.

PaddleOCR returns text lines with boxes. Its own ordering is left-to-right, which is wrong for Urdu and Pashto,
so the order is rebuilt here: columns -> rows -> direction-aware ordering inside each row -> paragraphs.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from .metrics import PASHTO_LETTERS, URDU_LETTERS

_ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))


def _is_arabic_letter(ch: str) -> bool:
    cp = ord(ch)
    return ch.isalpha() and any(lo <= cp <= hi for lo, hi in _ARABIC_RANGES)


def _is_latin_letter(ch: str) -> bool:
    return ch.isalpha() and ord(ch) < 0x250


def script_counts(text: str) -> Tuple[int, int]:
    """Returns (latin_letters, arabic_script_letters)."""
    return sum(map(_is_latin_letter, text)), sum(map(_is_arabic_letter, text))


def dominant_direction(text: str, default: str = "ltr") -> str:
    latin, arabic = script_counts(text)
    if latin == 0 and arabic == 0:
        return default
    return "rtl" if arabic >= latin else "ltr"


def detect_language(text: str) -> str:
    """Heuristic from the recognised characters: en, ur, ps, ar (Arabic script, undecided), mixed or unknown."""
    latin, arabic = script_counts(text)
    total = latin + arabic
    if total == 0:
        return "unknown"
    if latin / total >= 0.9:
        return "en"
    if arabic / total >= 0.9:
        pashto = sum(text.count(c) for c in PASHTO_LETTERS)
        urdu = sum(text.count(c) for c in URDU_LETTERS)
        if pashto > urdu:
            return "ps"
        if urdu > pashto:
            return "ur"
        return "ar"
    return "mixed"


@dataclass
class RawLine:
    text: str
    score: float
    polygon: List[List[float]]
    x1: float = field(init=False)
    y1: float = field(init=False)
    x2: float = field(init=False)
    y2: float = field(init=False)

    def __post_init__(self) -> None:
        xs = [p[0] for p in self.polygon]
        ys = [p[1] for p in self.polygon]
        self.x1, self.x2, self.y1, self.y2 = min(xs), max(xs), min(ys), max(ys)

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return max(self.y2 - self.y1, 1.0)

    @property
    def cx(self) -> float:
        return (self.x1 + self.x2) / 2

    @property
    def cy(self) -> float:
        return (self.y1 + self.y2) / 2


@dataclass
class Row:
    lines: List[RawLine]
    direction: str
    text: str
    score: float
    x1: float
    y1: float
    x2: float
    y2: float

    @property
    def height(self) -> float:
        return max(line.height for line in self.lines)


@dataclass
class Block:
    order: int
    role: str
    text: str
    confidence: float
    direction: str
    bbox: List[float]
    rows: List[Row]


def _weighted_score(lines: List[RawLine]) -> float:
    chars = sum(len(line.text.strip()) for line in lines) or 1
    return sum(line.score * len(line.text.strip()) for line in lines) / chars


def _split_columns(lines: List[RawLine], page_width: float, median_h: float) -> List[List[RawLine]]:
    narrow = [line for line in lines if line.width < 0.6 * page_width]
    if len(narrow) < 4:
        return [lines]
    merged: List[List[float]] = []
    for start, end in sorted((line.x1, line.x2) for line in narrow):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    min_gap = max(2.5 * median_h, 0.03 * page_width)
    cuts = [(a[1] + b[0]) / 2 for a, b in zip(merged, merged[1:]) if b[0] - a[1] >= min_gap]
    if not cuts or len(cuts) > 3:
        return [lines]
    columns: List[List[RawLine]] = [[] for _ in range(len(cuts) + 1)]
    for line in lines:
        columns[sum(1 for cut in cuts if line.cx > cut)].append(line)
    return [lines] if any(len(column) < 2 for column in columns) else columns


def _group_rows(lines: List[RawLine]) -> List[List[RawLine]]:
    rows: List[List[RawLine]] = []
    for line in sorted(lines, key=lambda item: item.cy):
        if rows:
            row = rows[-1]
            row_cy = sum(item.cy for item in row) / len(row)
            row_h = statistics.median(item.height for item in row)
            if abs(line.cy - row_cy) <= 0.5 * min(row_h, line.height):
                row.append(line)
                continue
        rows.append([line])
    return rows


def _make_row(lines: List[RawLine], forced: Optional[str], page_direction: str) -> Row:
    direction = forced or dominant_direction(" ".join(line.text for line in lines), page_direction)
    ordered = sorted(lines, key=lambda line: line.cx, reverse=(direction == "rtl"))
    return Row(
        lines=ordered,
        direction=direction,
        text=" ".join(line.text.strip() for line in ordered),
        score=_weighted_score(ordered),
        x1=min(line.x1 for line in ordered),
        y1=min(line.y1 for line in ordered),
        x2=max(line.x2 for line in ordered),
        y2=max(line.y2 for line in ordered),
    )


def _is_heading(row: Row, median_h: float) -> bool:
    return row.height >= 1.35 * median_h and len(row.text.split()) <= 14


def _split_paragraphs(rows: List[Row], median_h: float) -> List[List[Row]]:
    paragraphs: List[List[Row]] = []
    current: List[Row] = []
    for row in rows:
        if current:
            previous = current[-1]
            gap = row.y1 - previous.y2
            if gap > 0.85 * median_h or _is_heading(row, median_h) != _is_heading(previous, median_h):
                paragraphs.append(current)
                current = []
        current.append(row)
    if current:
        paragraphs.append(current)
    return paragraphs


def build_blocks(lines: List[RawLine], page_width: float, forced_direction: Optional[str]) -> List[Block]:
    lines = [line for line in lines if line.text.strip()]
    if not lines:
        return []
    median_h = statistics.median(line.height for line in lines)
    page_direction = forced_direction or dominant_direction(" ".join(line.text for line in lines))

    columns = _split_columns(lines, page_width, median_h)
    columns.sort(key=lambda column: sum(line.cx for line in column) / len(column), reverse=(page_direction == "rtl"))

    blocks: List[Block] = []
    for column in columns:
        rows = [_make_row(group, forced_direction, page_direction) for group in _group_rows(column)]
        for paragraph in _split_paragraphs(rows, median_h):
            text = "\n".join(row.text for row in paragraph)
            all_lines = [line for row in paragraph for line in row.lines]
            blocks.append(
                Block(
                    order=len(blocks),
                    role="heading" if all(_is_heading(row, median_h) for row in paragraph) else "paragraph",
                    text=text,
                    confidence=_weighted_score(all_lines),
                    direction=forced_direction or dominant_direction(text, page_direction),
                    bbox=[
                        min(row.x1 for row in paragraph),
                        min(row.y1 for row in paragraph),
                        max(row.x2 for row in paragraph),
                        max(row.y2 for row in paragraph),
                    ],
                    rows=paragraph,
                )
            )
    return blocks