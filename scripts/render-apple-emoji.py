#!/usr/bin/env python3
"""
Export every roster emoji from Apple's own colour font into `assets/raw-png/<id>.png`.

Apple draws each emoji, including skin tones and joined sequences, as one glyph. HarfBuzz
shapes the roster character to that glyph and the largest bitmap strike (its ppem is printed) is written out as a
PNG override, which the assembler prefers over any restyled SVG. Entries Apple has no glyph
for keep their restyled drawing.

Requires Python 3 with uharfbuzz, fonttools and pillow:
    python3 -m venv .venv-emoji && .venv-emoji/bin/pip install uharfbuzz fonttools pillow

Usage: python scripts/render-apple-emoji.py --font <AppleColorEmoji.ttf> [--audit]
"""
import argparse
import hashlib
import io
import json
import os
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "assets" / "emoji-manifest.json"
OUT = ROOT / "assets" / "raw-png"
LEDGER = ROOT / "assets" / "apple-emoji.json"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--font", required=True, help="Path to Apple Color Emoji (.ttf)")
    parser.add_argument("--audit", action="store_true", help="Only report coverage; write nothing")
    args = parser.parse_args()
    font_path = Path(args.font)
    if not font_path.is_file():
        sys.exit("Font not found: " + str(font_path))

    digest = hashlib.sha256(font_path.read_bytes()).hexdigest()
    font = TTFont(str(font_path), lazy=False)
    names = font.getGlyphOrder()
    # Bitmap strikes run from small to large. The largest is the one worth exporting.
    strikes = font["CBDT"].strikeData
    ppems = [int(size.bitmapSizeTable.ppemX) for size in font["CBLC"].strikes]
    strike, ppem = strikes[ppems.index(max(ppems))], max(ppems)
    shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(font_path))))

    entries = json.loads(MANIFEST.read_text())["entries"]
    exported, missing = {}, []
    for entry in entries:
        buffer = hb.Buffer()
        buffer.add_str(entry["char"])
        buffer.guess_segment_properties()
        hb.shape(shaper, buffer)
        infos = buffer.glyph_infos
        data = None
        if len(infos) == 1 and infos[0].codepoint:
            metric = strike.get(names[infos[0].codepoint])
            data = getattr(metric, "imageData", None)
        if not data:
            missing.append(entry["id"])
            continue
        image = Image.open(io.BytesIO(data)).convert("RGBA")
        exported[entry["id"]] = image

    sizes = sorted({image.size for image in exported.values()})
    print(f"Apple font {digest[:12]} at {ppem} px: {len(exported)}/{len(entries)} roster entries, exported sizes {sizes}, missing {len(missing)}")
    by_category: dict[str, int] = {}
    category_of = {entry["id"]: entry["category"] for entry in entries}
    for emoji_id in missing:
        by_category[category_of[emoji_id]] = by_category.get(category_of[emoji_id], 0) + 1
    print("  missing by category:", by_category)
    if args.audit:
        return

    # Remove overrides from an earlier run, including any not covered by this font.
    previous = json.loads(LEDGER.read_text()) if LEDGER.is_file() else {}
    for emoji_id in previous.get("ids", []):
        if emoji_id not in exported:
            (OUT / f"{emoji_id}.png").unlink(missing_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for emoji_id, image in exported.items():
        image.save(OUT / f"{emoji_id}.png", optimize=True)
    LEDGER.write_text(json.dumps({"font": "Apple Color Emoji", "sha256": digest, "ids": sorted(exported), "missing": missing}, indent=0) + "\n")
    print(f"  wrote {len(exported)} PNG overrides to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
