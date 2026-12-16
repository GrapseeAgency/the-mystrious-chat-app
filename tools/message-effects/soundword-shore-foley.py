#!/usr/bin/env python3
"""Original small SoundWord cues: synthesize at 44.1 kHz, then master with FFmpeg.

These are offline physical approximations, not field recordings. The same
assets are used by the sender's audition and receiver's semantic track. The
historical Word tones track still references the original separate files.

From the repository root: python3 tools/message-effects/soundword-shore-foley.py
Then refresh both native waveform tables with tools/message-effects/soundword-ink.py.
"""
from collections.abc import Iterable
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
import random
import struct
import subprocess
import tempfile

RATE = 44100
TARGET = 22050
DEST = Path(__file__).resolve().parents[2] / "apps/shared/message-effects"


def white(rng: random.Random, frames: int) -> list[float]:
    return [rng.uniform(-1, 1) for _ in range(frames)]


def band(noise: list[float], hz: float, q: float) -> list[float]:
    """Constant-peak bandpass; each caller specifies a physical sound band."""
    w = tau * hz / RATE
    a = sin(w) / (2 * q)
    b, a1, a2 = a / (1 + a), -2 * cos(w) / (1 + a), (1 - a) / (1 + a)
    x1 = x2 = y1 = y2 = 0.0
    result = []
    for x in noise:
        y = b * (x - x2) - a1 * y1 - a2 * y2
        result.append(y)
        x2, x1, y2, y1 = x1, x, y1, y
    return result


def ramp(t: float, start: float, end: float) -> float:
    u = min(1, max(0, (t - start) / (end - start)))
    return u * u * (3 - 2 * u)


def pulse(t: float, start: float, crest: float, end: float) -> float:
    return ramp(t, start, crest) * (1 - ramp(t, crest, end))


def smear(signal: list[float], rng: random.Random, delays: Iterable[float], level: float) -> None:
    """Damped near reflections, with no long tail beyond the short cue."""
    raw = signal[:]
    for when in delays:
        offset = round(when * RATE)
        gain = level * rng.uniform(.68, 1.0)
        damped = 0.0
        for i in range(offset, len(signal)):
            damped += .25 * (raw[i - offset] - damped)
            signal[i] += gain * damped
        level *= .54


def shore(frames: int, rng: random.Random) -> list[float]:
    # Low turbulent roll reaches the shore first, then a broader foam break
    # and a quieter retreat. Churning foam has independently timed bubbles.
    surge = band(white(rng, frames), 195, .64)
    shingle = band(white(rng, frames), 680, .77)
    foam = band(white(rng, frames), 2510, .82)
    breath = band(white(rng, frames), 4850, .82)
    bubbles = [0.] * frames
    for _ in range(78):
        start = rng.uniform(.27, .83)
        # The foam crest has more bursting bubbles than the approach.
        if rng.random() > .25 + .75 * pulse(start, .26, .49, .83):
            continue
        offset = round(start * RATE)
        duration = rng.uniform(.006, .032)
        hz = rng.uniform(420, 1700)
        gain = rng.uniform(.015, .048)
        for j in range(min(frames - offset, round(RATE * duration))):
            t = j / RATE
            # Rapid fall in bubble resonance as the pocket opens.
            phase = tau * hz * (t - .36 * t * t / duration)
            envelope = (1 - exp(-t * 2600)) * exp(-t / (.28 * duration))
            bubbles[offset + j] += gain * envelope * (sin(phase) + .21 * sin(2.4 * phase))
    result = []
    for i in range(frames):
        t = i / RATE
        roll = .32 * pulse(t, 0, .26, .67) + .68 * pulse(t, .115, .40, .82)
        broken = pulse(t, .255, .466, .91)
        retreat = pulse(t, .555, .69, .955)
        result.append(1.18 * roll * surge[i] + (.36 * roll + .20 * retreat) * shingle[i] +
                      (.58 * broken + .16 * retreat) * foam[i] +
                      (.29 * broken + .08 * retreat) * breath[i] + bubbles[i])
    return result


def rainfall(frames: int, rng: random.Random) -> list[float]:
    # Rain is numerous discrete impacts, not a loop of the sea wash. Mix
    # diffuse fine rain with nearby drops on a wet, relatively hard surface.
    patter = band(white(rng, frames), 3970, .78)
    roof = band(white(rng, frames), 1380, 1.05)
    strikes = band(white(rng, frames), 5750, 1.03)
    result = [(.128 * cloud + .045 * ground) * (.85 + .15 * sin(tau * 3.27 * i / RATE))
              for i, (cloud, ground) in enumerate(zip(patter, roof))]
    events = [(rng.uniform(.025, .88), rng.uniform(.026, .14), rng.uniform(710, 3400))
              for _ in range(54)]
    events += [(.138, .32, 1090), (.382, .35, 795), (.643, .29, 1320), (.814, .22, 1790)]
    for when, gain, hz in events:
        offset = round(when * RATE)
        ring = rng.uniform(.0048, .0105)
        decay = rng.uniform(.0018, .0041)
        # Very short impact and a separate, tiny cavity resonance. More
        # distant impacts do not ring loudly enough to become tonal.
        for j in range(min(frames - offset, round(.037 * RATE))):
            t = j / RATE
            contact = strikes[offset + j] * 1.75 * exp(-t / decay)
            phase = tau * (hz * t - 240 * t * t / .037)
            drop = (.38 * sin(phase) + .13 * sin(2.38 * phase)) * exp(-t / ring)
            result[offset + j] += gain * (1 - exp(-t * 1800)) * (contact + drop)
    return result


def glass(frames: int, rng: random.Random) -> list[float]:
    # A fingernail hits a small glass once, then the glass settles against
    # the surface with a quieter second contact. Mode ratios are inharmonic.
    contact = band(white(rng, frames), 5850, .92)
    modes = [(820, .21, .46), (1310, .17, .31), (2054, .13, .27),
             (2771, .109, .33), (3480, .082, .185), (4517, .064, .14),
             (5829, .051, .082), (7446, .036, .058)]
    phases = [rng.uniform(0, tau) for _ in modes]
    result = [0.] * frames
    for when, gain, soft in ((.062, 1.00, False), (.271, .30, True)):
        offset = round(when * RATE)
        for j in range(frames - offset):
            t = j / RATE
            partials = sum(weight * (1.14 if soft and index < 3 else .66 if soft else 1.0) *
                           exp(-t / decay) * sin(tau * frequency * t + phases[index])
                           for index, (frequency, decay, weight) in enumerate(modes))
            knock = .62 * contact[offset + j] * exp(-t * (355 if soft else 585))
            result[offset + j] += gain * (1 - exp(-t * 2800)) * (partials + knock)
    smear(result, rng, (.0089, .0182, .031), .16)
    return result


def master(label: str, seconds: float, synth, low_hz: int, high_hz: int, peak_db: float) -> None:
    rng = random.Random("Anuxeve SoundWord hand-modeled Foley v1 / " + label)
    values = synth(round(seconds * RATE), rng)
    for i, value in enumerate(values):
        t = i / RATE
        values[i] = value * ramp(t, 0, .018) * (1 - ramp(t, seconds - .102, seconds))
    shape = f"highpass=f={low_hz}:p=2,lowpass=f={high_hz}:p=2,aresample={TARGET}:resampler=soxr:precision=28"
    source = struct.pack(f"<{len(values)}f", *values)
    # Measure peak after antialias filtering, then use a constant gain. No
    # compressor or aggressive limiting that reshapes the actual accents.
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(RATE),
                          "-ac", "1", "-i", "pipe:0", "-af", shape, "-f", "f32le", "pipe:1"],
                          input=source, check=True, stdout=subprocess.PIPE).stdout
    samples = struct.unpack(f"<{len(raw) // 4}f", raw)
    gain = (10 ** (peak_db / 20)) / max(abs(x) for x in samples)
    data = struct.pack(f"<{len(samples)}f", *(value * gain for value in samples))
    path = DEST / f"soundword_foley_{label}.wav"
    with tempfile.TemporaryDirectory() as staging:
        export = Path(staging) / path.name
        # WAV only; no creation time or author tags, and no MP3/Opus pre-roll.
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(TARGET),
                        "-ac", "1", "-i", "pipe:0", "-af", "aresample=osf=s16:dither_method=triangular",
                        "-map_metadata", "-1", "-fflags", "+bitexact", "-c:a", "pcm_s16le", str(export)],
                        input=data, check=True)
        path.write_bytes(export.read_bytes())
    rms = sqrt(sum(x * x for x in samples) / len(samples)) * gain
    print(f"{path.name}: {len(samples)} samples, {path.stat().st_size} bytes, peak {peak_db:.1f} dBFS, RMS {rms:.4f}")


if __name__ == "__main__":
    master("sea", .96, shore, 91, 7600, -4.3)
    master("rain", .91, rainfall, 210, 8800, -5.0)
    master("glass", .86, glass, 250, 9180, -6.0)
