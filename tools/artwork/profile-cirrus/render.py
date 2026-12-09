"""Render the original Anuxeve cirrus optical-depth plate, offline, with Blender.

    blender -b --factory-startup -P tools/artwork/profile-cirrus/render.py -- /tmp/profile-cirrus.png

No external art, world or user inputs. No Blender/Python dependency ships with either app.
"""
from math import exp, pi, sin
from pathlib import Path
import struct
import sys
import zlib

from mathutils import Vector, noise

WIDTH, HEIGHT, SLICES = 768, 192, 11


def edge(a, b, v):
    t = max(0.0, min(1.0, (v - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def wind(x, y, z):
    def n(a, b, c):
        return noise.noise(Vector((a, b, c)), noise_basis='PERLIN_NEW')
    warp = n(x * 1.8 + 4.2, y * 2.4, z * .80 + 3.7)
    a = x * 3.15 + .20 * z
    b = y * 6.0 + 1.42 * warp - 1.25 * x
    large = n(a + 6.4, b + 7.1, z * 1.7 + 4.9)
    detail = n(2.2 * a, 2.9 * b + .40 * large, z * 2.1 + 9.3)
    filaments = n(4.8 * a, 8.3 * b + .7 * detail, 3.1 * z + 14.2)
    return max(0.0, .45 + .72 * large + .34 * detail + .19 * filaments)


def sample(x, y):
    # Orthographic rays through two shallow wind-sheared banks. Coordinates
    # and phase are in studio space; this is not a model of local weather.
    depth = 0.0
    center_a = .45 - .17 * sin(pi * (x + .03)) + .055 * sin(2.2 * pi * x)
    center_b = .59 - .12 * sin(pi * (x - .21))
    a = exp(-((x - .71) / .32) ** 2)
    b = .75 * exp(-((x - .23) / .23) ** 2)
    if y < .025 or y > .88:
        return 0
    for j in range(SLICES):
        z = (j + .5) / SLICES - .5
        shear = z * .046
        bank = (a * exp(-((y - center_a - shear) / .095) ** 2 - (z / .33) ** 2)
                + b * exp(-((y - center_b + shear) / .070) ** 2 - (z / .28) ** 2))
        if bank > .003:
            depth += bank * wind(x + .045 * z, y - shear, z) / SLICES
    opacity = 1.0 - exp(-depth * 5.4)
    edge_mask = edge(0, .09, x) * edge(0, .09, 1-x) * edge(.025, .10, y) * edge(.1, .18, 1-y)
    return round(255 * opacity * edge_mask)


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)


def render(path):
    # Native code supplies the light colour. Store one grey/alpha plate at
    # one sample density; there is no duplicate asset per local-time phase.
    rows = bytearray()
    for py in range(HEIGHT):
        rows.append(0)
        for px in range(WIDTH):
            rows.extend((255, sample((px+.5)/WIDTH, (py+.5)/HEIGHT)))
    header = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 4, 0, 0, 0)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) +
                     chunk(b'IDAT', zlib.compress(bytes(rows), 9)) + chunk(b'IEND', b''))


if __name__ == '__main__':
    render(Path(sys.argv[sys.argv.index('--')+1]))
