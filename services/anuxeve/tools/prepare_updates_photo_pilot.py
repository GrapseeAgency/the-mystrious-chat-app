"""Prepare pinned public-photo studies; never runs the matcher."""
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
    archive_schema = "anuxeve-updates-photo-archive-sources-v1"
    contemporary_schema = "anuxeve-updates-photo-contemporary-sources-v1"
    if lock["schema"] not in {pilot_schema, holdout_schema, archive_schema, contemporary_schema}:
        raise ValueError("unsupported source list")
    is_holdout = lock["schema"] == holdout_schema
    is_archive = lock["schema"] == archive_schema
    is_contemporary = lock["schema"] == contemporary_schema
    explicitly_labelled = is_archive or is_contemporary
    baselines = []
    if is_holdout:
        baselines.append((SETUP, lock["excludes_pilot_sha256"]))
    elif explicitly_labelled:
        expected = lock["excludes_source_manifests_sha256"]
        prior = (SETUP, SETUP.with_name("updates_photo_holdout_sources.json"))
        if is_contemporary:
            prior += (SETUP.with_name("updates_photo_archive_sources.json"),)
        if set(expected) != {path.name for path in prior}:
            raise ValueError("study must reference every earlier public source set")
        baselines.extend((path, expected[path.name]) for path in prior)
    baseline_assets = []
    for baseline, pinned_digest in baselines:
        raw = baseline.read_bytes()
        if sha(raw) != pinned_digest:
            raise ValueError("baseline manifest digest differs: " + baseline.name)
        baseline_assets.extend(json.loads(raw)["assets"])
    if baselines:
        for key in ("source_page", "image_url", "sha256"):
            entries = [entry[key] for entry in lock["assets"]]
            if len(set(entries)) != len(entries) or set(entries) & {entry[key] for entry in baseline_assets}:
                raise ValueError("study reuses a baseline or study source: " + key)
    assets = lock["assets"]
    labelled_pairs = []
    if explicitly_labelled:
        ids = {entry["id"] for entry in assets}
        allowed_cohorts = {"lookalike", "low-detail"}
        clusters = {}
        if is_contemporary:
            allowed_cohorts.add("screenshot")
            clusters = {entry["id"]: entry["source_cluster"] for entry in assets}
            if any(not isinstance(cluster, str) or not cluster.strip() for cluster in clusters.values()):
                raise ValueError("every contemporary original needs a source cluster")
        seen_pairs = set()
        for pair in lock["distinct_pairs"]:
            left, right, cohort = pair["left"], pair["right"], pair["cohort"]
            key = frozenset((left, right))
            if (len(key) != 2 or not key <= ids or key in seen_pairs
                    or cohort not in allowed_cohorts or not pair["basis"].strip()
                    or (is_contemporary and clusters[left] != clusters[right])):
                raise ValueError("invalid or repeated independently labelled pair")
            seen_pairs.add(key)
            labelled_pairs.append(("distinct", cohort, left + ".jpg", right + ".jpg"))
        if not labelled_pairs or set().union(*seen_pairs) != ids:
            raise ValueError("every explicitly labelled original must belong to a labelled pair")
    decoded = {}
    for entry in assets:
        tag = entry["id"]
        if (not isinstance(tag, str) or not 1 <= len(tag) <= 80
                or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in tag)
                or tag in decoded):
            raise ValueError("invalid or repeated asset identifier")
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

        if explicitly_labelled:
            pairs.extend(labelled_pairs)
        else:
            for left, right in combinations(assets, 2):
                cohort = "lookalike" if left["family"] == right["family"] else "unrelated"
                pairs.append(("distinct", cohort, left["id"] + ".jpg", right["id"] + ".jpg"))

        with (path / "pairs.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(("label", "cohort", "left", "right"))
            writer.writerows(pairs)
        receipt = {
            "schema": lock["schema"].replace("-sources-", "-material-"),
            "pairs": len(pairs),
            "originals": len(assets),
            "source_manifest_sha256": sha(source_bytes),
            "pairs_sha256": sha((path / "pairs.csv").read_bytes()),
            "pillow_version": pillow_version,
            "jpeg_version": features.version_codec("jpg"),
            "material_sha256": sha(json.dumps(image_digests, sort_keys=True).encode()),
            "purpose": ("multi-source contemporary stress material; no population or rollout inference" if is_contemporary
                        else "correlated archival stress material; no population or rollout inference" if is_archive
                        else "separate photo-source holdout; no population or rollout inference" if is_holdout
                        else "development pilot only; no population or rollout inference"),
        }
        (path / "material.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        (path / "sources.json").write_text(source_bytes.decode("utf-8"), encoding="utf-8")
        path.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory with pinned <id>.source objects")
    parser.add_argument("destination", type=Path, help="new directory in a trusted local workspace")
    parser.add_argument("--source-lock", type=Path, default=SETUP, help="pinned public photo study source list")
    args = parser.parse_args()
    prepare(args.source, args.destination, args.source_lock)
