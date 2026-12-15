"""Render Anuxeve's original, offline SoundWord one-shots. No samples or network."""
import math
import random
import struct
import wave
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "apps/shared/message-effects"
RATE = 22050
TAU = 2 * math.pi


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tone(f, t):
    return math.sin(TAU * f * t)


def render(name, duration, pitch=0):
    rng = random.Random(name)
    low = high = air = 0.0
    drops = [(rng.random() * duration, rng.randrange(940, 3450)) for _ in range(27)]
    frames = []
    for i in range(round(duration * RATE)):
        t = i / RATE
        white = rng.uniform(-1, 1)
        low += 0.033 * (white - low)
        high += 0.54 * (white - high)
        air += 0.002 * (white - air)
        if name == "sea":
            # Two approaching crests, a dark wash, then the short bright hiss of foam.
            swell = math.exp(-((t - .32) * 5) ** 2) + .62 * math.exp(-((t - .74) * 6) ** 2)
            v = (low - air) * (1 + swell) + (high - low) * .36 * swell ** 2
        elif name == "rain":
            v = .6 * high + .28 * low
            for when, hz in drops:
                age = t - when
                if 0 < age < .065:
                    v += smooth(age * 1100) * math.exp(-75 * age) * tone(hz * (1 + 4 * age), age)
        elif name == "wind":
            v = 2 * low + .9 * air + .14 * tone(410 + 42 * math.sin(4 * t), t)
            v *= smooth(t * 4) * smooth((duration - t) * 3)
        elif name == "bird":
            v = 0
            for onset, base in ((.013, 1550), (.172, 2020), (.332, 1810)):
                a = t - onset
                if 0 <= a <= .14:
                    v += math.sin(math.pi * a / .14) ** 2 * tone(base + a * 11200 - a * a * 49000, a)
        elif name == "heart":
            v = 0
            for onset, level in ((.01, 1), (.20, .72)):
                a = t - onset
                if a >= 0:
                    v += level * smooth(145 * a) * math.exp(-26 * a) * (tone(126 - 132 * a, a) + .18 * low)
        elif name == "bell":
            v = sum(gain * tone(hz, t) * math.exp(-decay * t) for gain, hz, decay in
                    ((.7, 884, 4), (.29, 2359, 8), (.19, 3308, 11), (.13, 891, 4.5)))
        else:
            # Short soft wooded mallet, tuned to a pentatonic scale.
            v = (tone(pitch, t) + .27 * tone(2.004 * pitch, t)) * math.exp(-10 * t)
            v += .15 * tone(4.1 * pitch, t) * math.exp(-26 * t)
        frames.append(v * smooth(t / .009) * smooth((duration - t) / .065))
    scale = .65 * 32767 / max(abs(x) for x in frames)
    with wave.open(str(OUT / ("soundword_" + name + ".wav")), "wb") as clip:
        clip.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        clip.writeframes(b"".join(struct.pack("<h", round(x * scale)) for x in frames))


if __name__ == "__main__":
    for key, length in (("sea", 1.06), ("rain", .78), ("wind", .85), ("bird", .49), ("heart", .47), ("bell", .65)):
        render(key, length)
    for index, note in enumerate((293.66, 329.63, 369.99, 440, 493.88)):
        render("note" + str(index), .32, note)
