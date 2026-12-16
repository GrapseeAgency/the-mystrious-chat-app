"""Author Wind Feather, Anuxeve's original native cirrus optical depth plate.

Blender 4.3.2:
    blender -b --factory-startup -t 1 -P tools/artwork/profile-cirrus/render_wind_feather.py -- cirrus.png

This projects an illustrated, wind-sheared ice-cloud density field. No stock
imagery, local weather, location, astronomical data or third-party media.
There is no Blender/Python dependency in either released app.
"""
from math import exp, pi, sin
from pathlib import Path
import struct
import sys
import zlib

from mathutils import Vector, noise


WIDTH, HEIGHT, RAYS = 768, 192, 21

# Silk before the main plume, the two separated wind feathers, an upper
# distant fleck lane, and a lower evaporating bank. Coordinates are plate
# fractions; every density, curve and offset here is original artwork.
# x-start, x-end, y, slope, curvature, width, strength, z, key
BANKS = (
    (-.02, .40, .277, .077, -.047, .018, .32, -.29, 17.0),
    (.51, .94, .204, -.046, .013, .018, .33, -.23, 26.0),
    (-.05, .57, .447, -.195, .096, .032, .83, -.06, 41.0),
    (.54, 1.08, .355, -.126, .048, .034, .87, .11, 54.0),
    (.09, .61, .627, -.192, .036, .021, .36, .26, 71.0),
    (.68, 1.06, .558, -.118, .036, .019, .35, .18, 88.0),
)

def smooth(lo, hi, x):
    if x <= lo:
        return 0.0
    if x >= hi:
        return 1.0
    t = (x - lo) / (hi - lo)
    return t * t * (3.0 - 2.0 * t)

def perlin(x, y, z):
    return noise.noise(Vector((x, y, z)), noise_basis="PERLIN_NEW")

def column(x):
    """Geometry shared by all rays in a column, not texture stamped per row."""
    parts = []
    for left, right, y0, tilt, curl, w, strength, zcenter, key in BANKS:
        u = (x - left) / (right - left)
        if not 0.0 < u < 1.0:
            continue
        taper = smooth(0, .16, u) * (1 - smooth(.70, 1, u))
        bend = y0 + tilt * (u - .48) + curl * sin(pi * u) + .012 * sin(2 * pi * u + key)
        front = .016 * perlin(x * 5.5, key, .31) + .007 * perlin(x * 12.6, key, 3.71)
        # The core blows into widening ice fallstreaks, instead of a symmetric stripe.
        spread = w * (.52 + .52 * taper + .25 * u)
        elongation = smooth(-.25, .32, perlin(x * 6.1, key, 1.8))
        pressure = (.32 + .68 * elongation) * taper * strength
        parts.append((bend + front, spread, pressure, zcenter, key, u))
    return parts

def opacity(x, y, parts):
    optical_depth = 0.0
    for center, width, weight, zcenter, key, u in parts:
        # Leave clear sky between the main systems. The tail is thinner and
        # fades toward torn ends; the head has the narrower, denser crest.
        if y < center - .069 or y > center + .106 or weight < .004:
            continue
        for p in range(RAYS):
            z = (p + .5) / RAYS - .5
            depth = (z - zcenter) / .22
            if abs(depth) > 2.5:
                continue
            shear = (z - zcenter) * (.040 + .024 * u)
            hx = x + z * .073
            ridge = perlin(hx * 7.7 + key, y * 9.0 - 2.7 * x, z * 2.8)
            delta = y - center - shear - .013 * ridge
            core = exp(-(delta / width) ** 2)
            branch = exp(-((delta - (.016 + .022 * u ** 1.5)) / (width * .68)) ** 2)
            hairs = perlin(hx * 13.5 + key, delta * 52.0 + z * 2.7, z * 5.3 + key)
            fractures = perlin(hx * 37.0 + key, delta * 153.0 + 1.9 * ridge, z * 6.1 + key)
            crest = smooth(-.47, .47, .71 * hairs + .29 * fractures + .19 * ridge)
            streaming = smooth(-.16, .62, .80 * hairs - .24 * fractures)
            bank = core * (.11 + .89 * crest ** 1.30) + .45 * branch * streaming ** 1.6
            optical_depth += exp(-depth * depth) * weight * bank / RAYS

    # Beer–Lambert transmittance; dusk/night color and light still come entirely
    # from the existing native renderer. The alpha skirt never creates a seam.
    a = .89 * (1.0 - exp(-5.20 * optical_depth))
    skirt = smooth(.005, .081, x) * smooth(.005, .084, 1 - x)
    skirt *= smooth(.025, .11, y) * smooth(.055, .14, 1 - y)
    return min(255, round(a * skirt * 255))

def chunk(tag, payload):
    return (struct.pack(">I", len(payload)) + tag + payload +
            struct.pack(">I", zlib.crc32(tag + payload) & 0xffffffff))

def render(target):
    columns = [column((px + .5) / WIDTH) for px in range(WIDTH)]
    rows = bytearray()
    for py in range(HEIGHT):
        rows.append(0)  # PNG filter: none
        y = (py + .5) / HEIGHT
        for px, parts in enumerate(columns):
            x = (px + .5) / WIDTH
            rows.extend((255, opacity(x, y, parts)))
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 4, 0, 0, 0)  # 8-bit gray + alpha
    target.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                       chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))

if __name__ == "__main__":
    render(Path(sys.argv[sys.argv.index("--") + 1]))
