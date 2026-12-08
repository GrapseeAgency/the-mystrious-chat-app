"""Prepare the public-photo development pilot; never runs the matcher."""
import argparse
import csv
import hashlib
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageOps, __version__ as pillow_version, features

LIMIT = 10 * 1024 * 1024
SETUP = Path(__file__).with_name("updates_photo_pilot_sources.json")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare(source, destination, source_lock=SETUP):
    source_bytes = source_lock.read_bytes()
    lock = json.loads(source_bytes)
    pilot_schema = "anuxeve-updates-photo-pilot-sources-v1"
    holdout_schema = "anuxeve-updates-photo-holdout-sources-v1"
    if lock["schema"] not in {pilot_schema, holdout_schema}:
        raise ValueError("unsupported source list")
    is_holdout = lock["schema"] == holdout_schema
    if is_holdout:
        pilot_bytes = SETUP.read_bytes()
        if lock["excludes_pilot_sha256"] != sha(pilot_bytes):
            raise ValueError("holdout must reference the pinned development pilot")
        baseline = json.loads(pilot_bytes)["assets"]
        for key in ("source_page", "image_url", "sha256"):
            holdout = [entry[key] for entry in lock["assets"]]
            if len(set(holdout)) != len(holdout) or set(holdout) & {entry[key] for entry in baseline}:
                raise ValueError("holdout reuses a pilot or holdout source: " + key)
    assets = lock["assets"]
    decoded = {}
    for entry in assets:
        tag = entry["id"]
        with (source / (tag + ".source")).open("rb") as f:
            raw = f.read(LIMIT + 1)
        if len(raw) > LIMIT or sha(raw) != entry["sha256"]:
            raise ValueError("source digest does not match: " + tag)
        with Image.open(BytesIO(raw)) as img:
            if img.format not in {"JPEG", "PNG"} or min(img.size) < (72 if is_holdout else 100) or img.width * img.height > 16_000_000:
                raise ValueError("unexpected source dimensions or format: " + tag)
            frame = ImageOps.exif_transpose(img).convert("RGBA")
            rgb = Image.new("RGB", frame.size, (245, 245, 245))
            rgb.paste(frame, mask=frame.getchannel("A"))
            rgb.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
            decoded[tag] = rgb

    if destination.exists() or destination.is_symlink():
        raise ValueError("destination already exists")
    pairs = []
    used = set()
    image_digests = {}
    with tempfile.TemporaryDirectory(prefix=".photo-pilot-", dir=destination.parent) as work:
        path = Path(work) / "output"
        photos = path / "photos"
        photos.mkdir(parents=True)

        def emit(name, image, quality=None):
            # No originating EXIF, GPS, profiles, or other metadata in derivatives.
            image.info.clear()
            if quality is None:
                image.save(photos / name, format="PNG")
            else:
                image.save(photos / name, format="JPEG", quality=quality, subsampling=2)
            data = (photos / name).read_bytes()
            if not data or len(data) > LIMIT:
                raise ValueError("derived image exceeds input bounds")
            digest = sha(data)
            if digest in used:
                raise ValueError("study produced unexpected identical bytes")
            used.add(digest)
            image_digests[name] = digest
            return name

        for tag, image in decoded.items():
            w, h = image.size
            base = emit(tag + ".jpg", image, 93)
            with Image.open(photos / base) as f:
                displayed = f.convert("RGB")
            variants = (
                ("resize", displayed.resize((w // 2, h // 2), Image.Resampling.LANCZOS), "jpg", 93),
                ("jpeg-reencode", displayed, "jpg", 58),
                ("format-change", displayed, "png", None),
                ("crop", displayed.crop((w // 10, h // 10, w - w // 10, h - h // 10)), "jpg", 93),
                ("rotation", displayed.transpose(Image.Transpose.ROTATE_90), "jpg", 93),
            )
            for cohort, frame, ext, quality in variants:
                name = emit(f"{tag}_{cohort}.{ext}", frame.copy(), quality)
                pairs.append(("same", cohort, base, name))

        for left, right in combinations(assets, 2):
            cohort = "lookalike" if left["family"] == right["family"] else "unrelated"
            pairs.append(("distinct", cohort, left["id"] + ".jpg", right["id"] + ".jpg"))

        with (path / "pairs.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(("label", "cohort", "left", "right"))
            writer.writerows(pairs)
        receipt = {
            "schema": "anuxeve-updates-photo-holdout-material-v1" if is_holdout else "anuxeve-updates-photo-pilot-material-v1",
            "pairs": len(pairs),
            "originals": len(assets),
            "source_manifest_sha256": sha(source_bytes),
            "pairs_sha256": sha((path / "pairs.csv").read_bytes()),
            "pillow_version": pillow_version,
            "jpeg_version": features.version_codec("jpg"),
            "material_sha256": sha(json.dumps(image_digests, sort_keys=True).encode()),
            "purpose": ("separate photo-source holdout; no population or rollout inference" if is_holdout
                        else "development pilot only; no population or rollout inference"),
        }
        (path / "material.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        (path / "sources.json").write_text(source_bytes.decode("utf-8"), encoding="utf-8")
        path.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory with pinned <id>.source objects")
    parser.add_argument("destination", type=Path, help="new directory in a trusted local workspace")
    parser.add_argument("--source-lock", type=Path, default=SETUP, help="pinned pilot or holdout source list")
    args = parser.parse_args()
    prepare(args.source, args.destination, args.source_lock)
