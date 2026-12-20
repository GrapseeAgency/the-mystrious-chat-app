"""Gate the native Wisteria proof, assemble a straight contact sheet, never alter exposure."""
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageStat

FRAMES = (708, 714, 719, 726, 748, 751, 756, 762)
LABELS = ("Approach enters", "Wing stroke", "Landing", "On the living twig",
          "Before release", "Take-off", "Departure wing stroke", "Departure clears")
ROOT = Path(sys.argv[1]).resolve(strict=True)
CHECK = json.loads((ROOT / "Wisteria-R10-Fixed-Flight.geometry.json").read_text(encoding="utf-8"))
STILL = ROOT / "stills"
assert CHECK["visible_frames"] == 55 and CHECK["guard_frames"] == [707, 763]
assert CHECK["min_conservative_margin"] > .087 and CHECK["meets_ray_gate"]
width, height = CHECK["size"]
assert (width, height) == (960, 540)
gutter, caption = 12, 26
sheet = Image.new("RGB", (width * 2 + gutter * 3, (height + caption) * 4 + gutter * 5), (19, 25, 22))
draw = ImageDraw.Draw(sheet)
rows = []


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def mask(path):
    with Image.open(path) as im:
        assert im.size == (width, height)
        return im.convert("L").point(lambda v: 255 if v >= 127 else 0)


for i, (frame, label) in enumerate(zip(FRAMES, LABELS)):
    frame_path = STILL / f"flight-{frame:04}.png"
    bird_path = STILL / f"bird-mask-{frame:04}.png"
    twig_path = STILL / f"twig-mask-{frame:04}.png"
    bird = mask(bird_path)
    twig = mask(twig_path)
    count = bird.histogram()[255]
    box = bird.getbbox()
    print("Native bird mask", frame, count, box, flush=True)
    assert count >= 45 and box and box[2] - box[0] >= 10 and box[3] - box[1] >= 9, (frame, count, box)
    assert min(box[0], box[1], width-box[2], height-box[3]) >= 20
    with Image.open(frame_path) as im:
        assert im.size == (width, height)
        image = im.convert("RGB")
    level = ImageStat.Stat(image.convert("L"), mask=bird)
    print("Native camera beauty luma", frame, level.mean[0], level.stddev[0], flush=True)
    assert 10 < level.mean[0] < 246 and level.stddev[0] > 3.5, (frame, level.mean, level.stddev)
    near_twig = None
    if frame == 726:
        uv = CHECK["frame_data"][str(frame)]["root_uv_from_top"]
        x, y = round(uv[0]*width), round(uv[1]*height)
        near_twig = twig.crop((x-18, y-18, x+19, y+19)).histogram()[255]
        assert near_twig >= 12, ("No visible native branch near seat", near_twig)
    xy = (gutter + (i%2)*(width+gutter), gutter + (i//2)*(height+caption+gutter))
    sheet.paste(image, xy)
    draw.text((xy[0]+6, xy[1]+height+7), f"{frame:04}   {label}", fill=(225, 227, 213))
    rows.append({"frame": frame, "label": label, "native_png_sha256": sha(frame_path),
                 "bird_mask_sha256": sha(bird_path), "twig_mask_sha256": sha(twig_path),
                 "bird_visible_px": count, "bird_box_xyxy": list(box), "near_twig_px": near_twig,
                 "bird_luma_mean": level.mean[0], "bird_luma_deviation": level.stddev[0]})

assert len({r["native_png_sha256"] for r in rows}) == len(FRAMES), "duplicate render frames"
image = ROOT / "Wisteria-R10-Fixed-Flight-contact.jpg"
assert not image.exists()
sheet.save(image, format="JPEG", quality=91, subsampling=0, optimize=True)
with Image.open(image) as im:
    im.verify()
with (ROOT / "Wisteria-R10-Fixed-Flight.review.json").open("x", encoding="utf-8") as f:
    json.dump({"master_sha256": CHECK["source_sha256"], "sheet_sha256": sha(image), "bytes": image.stat().st_size,
               "canvas": list(sheet.size), "stills": rows, "native_fps": CHECK["native_fps"],
               "scope": "One fixed native camera, eight sampled R9 frames. Not a rendered full motion clip, a modified master, or a photoreal/app acceptance proof."}, f, indent=2)
    f.write("\n")
print("WISTERIA_NATIVE_FLIGHT_CONTACT_VERIFIED", sha(image), image.stat().st_size, flush=True)
