"""PageForge — turn structured JSON into a print-ready A5 PDF book.

Usage:
    python -m pageforge.cli --data data/example_book.json --out sample_book.pdf
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw
from .engine import F, PAGE_W, PAGE_H, ML, MR, MT, MB, ACCENT, render_entry


def render_cover(title: str, subtitle: str, theme: str = "navy") -> Image.Image:
    palettes = {
        "navy": ((14, 12, 42), (36, 26, 74), (242, 198, 64)),
        "cream": ((250, 245, 234), (235, 224, 204), (150, 110, 40)),
        "crimson": ((92, 12, 30), (148, 24, 48), (248, 212, 100)),
    }
    c0, c1, gold = palettes.get(theme, palettes["navy"])
    im = Image.new("RGB", (PAGE_W, PAGE_H), c0)
    # smooth vertical gradient
    d = ImageDraw.Draw(im)
    for y in range(PAGE_H):
        t = y / max(PAGE_H - 1, 1)
        d.line([(0, y), (PAGE_W, y)], fill=tuple(int(c0[i] * (1 - t) + c1[i] * t) for i in range(3)))
    # ornamental gold frame
    d.rectangle((90, 90, PAGE_W - 90, PAGE_H - 90), outline=gold, width=4)
    d.rectangle((112, 112, PAGE_W - 112, PAGE_H - 112), outline=(*gold,), width=1)
    d.line((PAGE_W // 2 - 120, 700, PAGE_W // 2 + 120, 700), fill=gold, width=4)

    f_title = F.get("georgiab.ttf", 108)
    f_sub = F.get("georgia.ttf", 46)
    f_tag = F.get("georgia.ttf", 34)
    light = (255, 255, 255) if theme != "cream" else (36, 28, 22)

    y = 780
    for line in _fit_wrap(d, title, f_title, PAGE_W - 2 * ML):
        bb = d.textbbox((0, 0), line, font=f_title)
        d.text(((PAGE_W - (bb[2] - bb[0])) // 2, y), line, font=f_title, fill=gold)
        y += 135
    y += 70
    for line in _fit_wrap(d, subtitle, f_sub, PAGE_W - 2 * ML):
        bb = d.textbbox((0, 0), line, font=f_sub)
        d.text(((PAGE_W - (bb[2] - bb[0])) // 2, y), line, font=f_sub, fill=light)
        y += 70
    tag = "A DAILY REFLECTION READER"
    bb = d.textbbox((0, 0), tag, font=f_tag)
    d.text(((PAGE_W - (bb[2] - bb[0])) // 2, PAGE_H - 360), tag, font=f_tag, fill=gold)
    return im


def _fit_wrap(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textbbox((0, 0), trial, font=font)[2] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_pdf(data_path: Path, out_path: Path) -> int:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    pages = [
        render_cover(data.get("title", "Untitled Book"),
                     data.get("subtitle", ""),
                     data.get("theme", "navy"))
    ]
    for i, entry in enumerate(data.get("entries", []), 1):
        pages.append(render_entry(entry, i))
    # back cover
    back, d = Image.new("RGB", (PAGE_W, PAGE_H), (14, 12, 42)), None
    d = ImageDraw.Draw(back)
    d.rectangle((90, 90, PAGE_W - 90, PAGE_H - 90), outline=ACCENT, width=3)
    f = F.get("georgiab.ttf", 56)
    quote = data.get("closing_note", "Small steps, taken daily, change a life.")
    y = 900
    for line in _fit_wrap(d, quote, f, PAGE_W - 2 * ML):
        bb = d.textbbox((0, 0), line, font=f)
        d.text(((PAGE_W - (bb[2] - bb[0])) // 2, y), line, font=f, fill=ACCENT)
        y += 85
    pages.append(back)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(out_path, "PDF", resolution=300, save_all=True, append_images=pages[1:])
    return len(pages)


def main():
    ap = argparse.ArgumentParser(description="Build a print-ready PDF book from JSON")
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--out", default=Path("book.pdf"), type=Path)
    args = ap.parse_args()
    n = build_pdf(args.data, args.out)
    print(f"Wrote {args.out} ({n} pages)")


if __name__ == "__main__":
    main()
