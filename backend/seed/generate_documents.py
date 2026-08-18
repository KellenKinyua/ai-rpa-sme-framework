"""Renders synthetic document text (from app.ml.training_data) onto page
images, so the OCR pipeline has real scanned-look documents to read instead
of being fed text directly. A subset are deliberately degraded (blur, low
contrast, skew) to produce the realistic low-confidence exceptions a
defense panel would expect to see in the review queue.
"""
from __future__ import annotations

import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TITLE_FONT = ImageFont.load_default(size=34)
BODY_FONT = ImageFont.load_default(size=30)

PAGE_SIZE = (1100, 650)
MARGIN = 40
LINE_HEIGHT = 52


def render_text_to_image(text: str, degrade: bool = False, rng: random.Random | None = None) -> Image.Image:
    rng = rng or random
    img = Image.new("RGB", PAGE_SIZE, "white")
    draw = ImageDraw.Draw(img)

    lines = text.strip("\n").split("\n")
    y = MARGIN
    for i, line in enumerate(lines):
        font = TITLE_FONT if i < 2 else BODY_FONT
        draw.text((MARGIN, y), line, fill="black", font=font)
        y += LINE_HEIGHT

    if degrade:
        img = img.rotate(rng.uniform(-3.5, 3.5), fillcolor="white", expand=False)
        img = img.filter(ImageFilter.GaussianBlur(radius=rng.uniform(1.4, 2.6)))
        # Reduce contrast by blending toward mid-grey.
        grey = Image.new("RGB", img.size, (150, 150, 150))
        img = Image.blend(img, grey, alpha=rng.uniform(0.25, 0.4))

    return img


def save_document_image(text: str, out_path: str, degrade: bool = False, rng: random.Random | None = None) -> None:
    img = render_text_to_image(text, degrade=degrade, rng=rng)
    img.save(out_path)
