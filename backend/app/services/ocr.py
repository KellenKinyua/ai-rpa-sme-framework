"""OCR service: wraps Tesseract (via pytesseract) to turn a scanned document
image or single-page PDF into text plus a confidence score.

Runs fully locally/offline -- no external API calls.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytesseract
from PIL import Image


@dataclass
class OCRResult:
    text: str
    confidence: float  # 0-100, mean word-level confidence


def _load_first_page(file_path: Path) -> Image.Image:
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        from pdf2image import convert_from_path

        pages = convert_from_path(str(file_path), dpi=300, first_page=1, last_page=1)
        if not pages:
            raise ValueError(f"Could not render any pages from PDF: {file_path}")
        return pages[0]
    return Image.open(file_path)


def run_ocr(file_path: str | Path) -> OCRResult:
    file_path = Path(file_path)
    image = _load_first_page(file_path)
    if image.mode != "L":
        image = image.convert("L")

    data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

    lines: dict[tuple, list[str]] = {}
    confidences = []
    n = len(data["text"])
    for i in range(n):
        word = data["text"][i].strip()
        if not word:
            continue
        try:
            conf_val = float(data["conf"][i])
        except (TypeError, ValueError):
            continue
        if conf_val < 0:
            continue
        confidences.append(conf_val)
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        lines.setdefault(key, []).append(word)

    text = "\n".join(" ".join(words) for words in lines.values())
    confidence = sum(confidences) / len(confidences) if confidences else 0.0
    return OCRResult(text=text, confidence=round(confidence, 1))
