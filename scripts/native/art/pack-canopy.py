"""Pack one transparent art render for Android drawable-nodpi and iOS assets."""
from pathlib import Path
from sys import argv

from PIL import Image

if len(argv) != 3:
    raise SystemExit("Usage: python pack-canopy.py <render.png> <mobile.png>")
with Image.open(Path(argv[1])) as source:
    source.convert("RGBA").quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(
        Path(argv[2]), optimize=True,
    )
