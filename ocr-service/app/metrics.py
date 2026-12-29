from __future__ import annotations

import re
import unicodedata
from typing import Iterable

PASHTO_LETTERS = "ټډړږښڼۍځڅګ"
URDU_LETTERS = "ٹڈڑںےھہ"

_ZERO_WIDTH = re.compile("[\u200b\u200c\u200d\u200e\u200f\u2066-\u2069\ufeff]")
_DIACRITICS = re.compile("[\u064b-\u065f\u0670\u06d6-\u06ed]")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = _ZERO_WIDTH.sub("", text)
    text = _DIACRITICS.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def edit_distance(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        current = [i]
        for j, cb in enumerate(b, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def character_error_rate(reference: str, hypothesis: str) -> float:
    ref, hyp = normalize(reference), normalize(hypothesis)
    if not ref:
        return 0.0 if not hyp else 1.0
    return edit_distance(ref, hyp) / len(ref)


def letter_recall(reference: str, hypothesis: str, letters: Iterable[str]) -> float:
    """Share of the given special letters in the reference that also appear in the hypothesis (1.0 if none needed)."""
    wanted = set(letters)
    ref_letters = [c for c in normalize(reference) if c in wanted]
    if not ref_letters:
        return 1.0
    hyp_text = normalize(hypothesis)
    hits = sum(1 for c in ref_letters if c in hyp_text)
    return hits / len(ref_letters)