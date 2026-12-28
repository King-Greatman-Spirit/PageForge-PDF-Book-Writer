"""PageForge — print-ready A5 page design engine.

Generic editorial layout engine for books, journals and reflective readers.
Renders 148 x 210 mm pages at 300 DPI with clean typography, section icons,
hairline rules and page numbers.
"""
from __future__ import annotations
import os
from PIL import Image, ImageDraw, ImageFont

DPI = 300
MM = DPI / 25.4
PAGE_W, PAGE_H = int(148 * MM), int(210 * MM)   # 1748 x 2480
ML = MR = 165
MT = MB = 205
CONTENT_W = PAGE_W - ML - MR

PAPER = (255, 255, 255)
INK = (24, 24, 24)
INK_SOFT = (58, 58, 58)
GRAY = (118, 118, 118)
RULE = (206, 206, 206)
ACCENT = (188, 146, 42)
TINT = (247, 247, 245)

FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


class FontBook:
    def __init__(self):
        self._cache = {}

    def get(self, name: str, size: int) -> ImageFont.FreeTypeFont:
        key = (name, size)
        if key not in self._cache:
            candidates = [
                os.path.join(FONT_DIR, name),
                os.path.join(FONT_DIR, "georgia.ttf"),
                os.path.join(FONT_DIR, "arial.ttf"),
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            ]
            path = next((c for c in candidates if os.path.exists(c)), None)
            self._cache[key] = ImageFont.truetype(path, size) if path else ImageFont.load_default()
        return self._cache[key]


F = FontBook()


def wrap(draw, text: str, font, max_w: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=font)[2] <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def new_page(page_no: int | None = None, tint=TINT) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(im)
    # header hairline
    d.line([(ML, MT - 55), (PAGE_W - MR, MT - 55)], fill=RULE, width=2)
    if page_no is not None:
        f = F.get("georgia.ttf", 34)
        bb = d.textbbox((0, 0), str(page_no), font=f)
        d.text(((PAGE_W - (bb[2] - bb[0])) // 2, PAGE_H - MB + 55), str(page_no), font=f, fill=GRAY)
    return im, d


def draw_section(d, y: int, heading: str, paras: list[str], accent=ACCENT) -> int:
    f_head = F.get("georgiab.ttf", 44)
    f_body = F.get("georgia.ttf", 38)
    d.text((ML, y), heading.upper(), font=f_head, fill=accent)
    y += 78
    for para in paras:
        for line in wrap(d, para, f_body, CONTENT_W):
            d.text((ML, y), line, font=f_body, fill=INK)
            y += 58
        y += 26
    return y


def render_entry(entry: dict, page_no: int) -> Image.Image:
    im, d = new_page(page_no)
    y = MT
    f_title = F.get("georgiab.ttf", 66)
    for line in wrap(d, entry.get("title", "Untitled"), f_title, CONTENT_W):
        d.text((ML, y), line, font=f_title, fill=INK)
        y += 88
    y += 24
    d.line([(ML, y), (ML + 180, y)], fill=ACCENT, width=4)
    y += 54
    for sec in entry.get("sections", []):
        y = draw_section(d, y, sec.get("heading", "Reflection"), sec.get("paras", []))
        y += 24
    return im
