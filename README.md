# PageForge — PDF Book Writer

> Turn structured JSON into a beautiful, print-ready A5 PDF book.

PageForge is a lightweight Python publishing toolkit for creating reflective readers, journals, devotionals, workbooks, and small books. Write your content once in clean JSON and render editorial-quality A5 pages at 300 DPI with a assembled cover, back cover, and page numbers.

## Why PageForge?

- **JSON-driven content** — keep writing separate from layout
- **Print-ready A5 (148 × 210 mm @ 300 DPI)** — crisp typography, generous margins, hairline rules
- **Three cover themes** — Midnight, Ivory, and Crimson, or bring your own artwork
- **Zero heavy dependencies** — just Pillow
- **Fast batch builds** — regenerate an entire book in seconds

## Quick start

```bash
pip install -r requirements.txt
python -m pageforge.cli --data data/example_book.json --out my_book.pdf
```

## JSON format

```json
{
  "title": "Quiet Strength",
  "subtitle": "A 3-Day Reflection on Courage, Clarity & Grace",
  "theme": "navy",
  "closing_note": "Small steps, taken daily, change a life.",
  "entries": [
    {
      "title": "Day 1 — Begin Again",
      "sections": [
        { "heading": "Reading", "paras": ["..."] },
        { "heading": "Reflection", "paras": ["..."] }
      ]
    }
  ]
}
```

## Project layout

| Path | Purpose |
|---|---|
| `pageforge/engine.py` | A5 geometry, typography, wrapping and page rendering |
| `pageforge/cli.py` | Cover/back-cover rendering and PDF assembly |
| `data/example_book.json` | Complete sample book |
| `data/reading_plan.template.json` | Reusable reading-plan structure |
| `assets/` | Three generic decorative cover artworks |
| `samples/quiet_strength.pdf` | Generated 5-page sample output |

## Customising

- Change the palette in `pageforge/engine.py` (`PAPER`, `INK`, `ACCENT`)
- Add themes in `render_cover()` inside `pageforge/cli.py`
- Swap `assets/` for your own cover art

## License

MIT — use it, remix it, and build something that blesses lives.

---

Built with care for writers, teachers, and anyone who believes a good book can change a day.
