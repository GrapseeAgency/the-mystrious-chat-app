"""Freeze fictional, local photo-review stress fixtures. Never runs the matcher."""
import argparse
import csv
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw, ImageFont, __version__ as pillow_version, features


PALETTES = (
    ("#f6f1e7", "#283e39", "#bc6138"),
    ("#161e2c", "#dce4ed", "#78b7cb"),
    ("#eff3f9", "#344669", "#ad5947"),
    ("#ece9f1", "#40364d", "#763e88"),
    ("#e8eee3", "#2d4837", "#76553b"),
    ("#251f20", "#f5e9d2", "#d79768"),
)
SUBJECTS = (
    ("Harbor crossing", "Garden workshop"),
    ("Small press fair", "Hilltop rehearsal"),
    ("Evening ferry", "Morning market"),
    ("Paper lanterns", "Ceramic bowls"),
    ("North trail", "South courtyard"),
    ("Seed exchange", "Archive reading"),
)
KINDS = ("notice", "article", "dashboard", "low-detail")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def draw_original(kind, index, variant):
    """Each pair is two distinct fictional posts using the same visual template."""
    bg, fg, accent = PALETTES[index]
    width, height = {
        "notice": (480, 640), "article": (600, 480),
        "dashboard": (640, 400), "low-detail": (512, 512),
    }[kind]
    image = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(image)
    title = SUBJECTS[index][variant]

    def label(x, y, value, size, color=fg):
        draw.text((x, y), value, font=ImageFont.load_default(size=size), fill=color)

    if kind == "notice":
        draw.rectangle((0, 0, width - 1, 146), fill=fg)
        draw.rectangle((43, 176, width - 43, 183), fill=accent)
        label(43, 41, "FIELD BULLETIN", 29, bg)
        label(43, 226, title, 30)
        label(43, 310, ("THURSDAY / 17:30", "SATURDAY / 08:45")[variant], 19)
        label(43, 552, ("NORTH ENTRANCE", "WEST ENTRANCE")[variant], 17)
    elif kind == "article":
        draw.rectangle((36, 84, width - 36, 87), fill=accent)
        label(36, 28, "THE LOCAL REGISTER", 20)
        label(36, 108, title, 33)
        label(36, 170, ("Notes from the water", "Notes from the square")[variant], 19)
        body = (
            ("A morning walk started at the old wall.", "Two benches now face the river.",
             "The shorter path opens after sunrise."),
            ("The book room has moved across the lane.", "Readers meet in the smaller hall.",
             "Doors open before the first reading."),
        )[variant]
        for row, line in enumerate(body):
            label(36, 247 + row * 35, line, 16)
    elif kind == "dashboard":
        draw.rectangle((0, 0, 150, height - 1), fill=fg)
        label(20, 30, "OVERVIEW", 17, bg)
        for row, tab in enumerate(("Activity", "Schedule", "Reference")):
            label(20, 106 + 48 * row, tab, 15, bg)
        label(180, 35, title, 25)
        for column, v in enumerate(((39, 59, 26, 67), (43, 54, 33, 63))[variant]):
            x = 222 + 86 * column
            draw.rectangle((x, 301 - v * 2, x + 29, 301), fill=accent)
            label(x, 321, str(v), 16)
    else:
        # Two largely blank compositions; distinct poster mark and artwork.
        x = 217 + 24 * variant
        y = 218 + (index % 3) * 5
        if index % 2:
            draw.rectangle((x, y, x + 50, y + 37), fill=accent)
        else:
            draw.ellipse((x, y, x + 43, y + 43), fill=accent)
        label(197, 285, ("FIELD / A", "FIELD / B")[variant], 15)
    return image


def prepare(destination):
    if destination.exists() or destination.is_symlink():
        raise ValueError("destination already exists")
    names = {}
    seen = set()
    pairs = []
    with tempfile.TemporaryDirectory(prefix=".photo-stress-", dir=destination.parent) as tmp:
        output = Path(tmp) / "material"
        photos = output / "photos"
        photos.mkdir(parents=True)

        def emit(tag, image, quality=None):
            ext = "jpg" if quality is not None else "png"
            name = f"{tag}.{ext}"
            buffer = BytesIO()
            if quality is None:
                image.save(buffer, format="PNG")
            else:
                image.save(buffer, format="JPEG", quality=quality, subsampling=2)
            data = buffer.getvalue()
            digest = sha(data)
            if digest in seen or not 0 < len(data) <= 10 * 1024 * 1024:
                raise ValueError("fixture is duplicated or out of bounds: " + name)
            seen.add(digest)
            names[name] = digest
            (photos / name).write_bytes(data)
            return name

        originals = {}
        for kind in KINDS:
            for index in range(len(PALETTES)):
                pair = []
                for variant in (0, 1):
                    tag = f"{kind}-{index + 1}-{variant + 1}"
                    base = emit(tag, draw_original(kind, index, variant), 93)
                    pair.append(base)
                    with Image.open(photos / base) as source:
                        image = source.convert("RGB")
                    width, height = image.size
                    variants = (
                        ("resize", image.resize((width // 2, height // 2), Image.Resampling.LANCZOS), 93),
                        ("jpeg-reencode", image, 58),
                        ("format-change", image, None),
                        ("crop", image.crop((width // 10, height // 10, width - width // 10, height - height // 10)), 93),
                        ("rotation", image.transpose(Image.Transpose.ROTATE_90), 93),
                    )
                    for cohort, frame, quality in variants:
                        pairs.append(("same", cohort, base, emit(f"{tag}-{cohort}", frame, quality)))
                originals[kind, index] = pair
                cohort = "low-detail" if kind == "low-detail" else "screenshot"
                pairs.append(("distinct", cohort, *pair))
        for index in range(len(PALETTES)):
            pairs.append(("distinct", "unrelated", originals["notice", index][0],
                          originals["dashboard", (index + 1) % len(PALETTES)][1]))

        manifest = output / "pairs.csv"
        with manifest.open("w", encoding="ascii", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(("label", "cohort", "left", "right"))
            writer.writerows(pairs)
        receipt = {
            "schema": "anuxeve-updates-photo-synthetic-stress-v1",
            "purpose": "fictional stress fixtures, correlated by template; not a launch holdout",
            "originals": 2 * len(originals),
            "template_pairs": len(originals),
            "photos": len(names),
            "pairs": len(pairs),
            "pairs_sha256": sha(manifest.read_bytes()),
            "material_sha256": sha(json.dumps(names, sort_keys=True).encode("ascii")),
            "pillow_version": pillow_version,
            "jpeg_version": features.version_codec("jpg"),
            "freetype_version": features.version_module("freetype2"),
            "zlib_version": features.version_codec("zlib"),
        }
        (output / "material.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="ascii")
        output.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory in a trusted local workspace")
    prepare(parser.parse_args().destination)
