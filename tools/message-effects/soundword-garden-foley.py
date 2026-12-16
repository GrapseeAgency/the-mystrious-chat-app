#!/usr/bin/env python3
"""Seven original SoundWord one-shots, not field recordings or sampled effects.

The companion shore source provides the deterministic filter and PCM mastering
stage; it isn't rerun by this module. Render these seven, then regenerate the
native envelopes using soundword-ink.py. Keep the earlier Word tones audio.
"""
from math import exp, pi, sin, tau
from pathlib import Path
import runpy

dsp = runpy.run_path(str(Path(__file__).with_name("soundword-shore-foley.py")))
RATE = dsp["RATE"]
band, master, pulse, ramp, smear, white = (dsp[name] for name in ("band", "master", "pulse", "ramp", "smear", "white"))


def wind(frames, rng):
    # Two dry gusts flex leaves at different rates. Broad, turbulent air
    # plus small sliding edges, not the tonal whistle of the earlier cue.
    room = band(white(rng, frames), 245, .68)
    branch = band(white(rng, frames), 1370, .74)
    leaves = band(white(rng, frames), 3250, .95)
    tips = band(white(rng, frames), 6760, .98)
    clusters = [(start, start + rng.uniform(.012, .038), start + rng.uniform(.04, .11),
                 rng.uniform(.018, .12)) for start in [rng.uniform(.11, .81) for _ in range(27)]]
    out = []
    for i in range(frames):
        t = i / RATE
        swell = .70 * pulse(t, .027, .243, .562) + .83 * pulse(t, .360, .652, .962)
        shimmer = sum(level * pulse(t, start, peak, end) for start, peak, end, level in clusters)
        flap = .68 + .21 * sin(tau * 14.9 * t) + .11 * sin(tau * 23.7 * t)
        out.append(.81 * swell ** 1.28 * room[i] + (.07 + .36 * swell) * branch[i] +
                   (.40 * swell * flap + .32 * shimmer) * leaves[i] + shimmer * tips[i])
    return out


def bird(frames, rng):
    # Five short syllables from two coupled oscillators with changing breath
    # pressure. Frequency curves are integrated rather than resetting pitch
    # mid-note. An imagined garden call; no claim about the species.
    throat = band(white(rng, frames), 3200, 1.2)
    air = band(white(rng, frames), 6050, .7)
    out = [0.] * frames
    calls = ((.051, .110, 1980, 3290, .79, 38), (.194, .100, 2770, 4220, .85, 46),
             (.332, .079, 2380, 3190, .70, 49), (.443, .166, 1820, 3770, 1.00, 31),
             (.680, .111, 2130, 2940, .72, 55))
    for start, duration, low, crest, strength, vibration in calls:
        offset = round(start * RATE)
        phase_a, phase_b = rng.uniform(0, tau), rng.uniform(0, tau)
        for j in range(min(frames-offset, round(duration * RATE))):
            t = j / RATE
            u = t / duration
            voiced = pulse(u, .0, .37, .995)
            frequency = low + (crest - low) * pulse(u, .02, .46, 1.0) + 45 * sin(tau * vibration * t)
            phase_a += tau * frequency / RATE
            phase_b += tau * (frequency * 1.247 + 27 * sin(tau * 17 * t)) / RATE
            secondary = pulse(u, .24, .55, .94)
            body = (.65 * sin(phase_a + .13 * sin(phase_b)) + .12 * secondary * sin(phase_b) +
                    .081 * sin(2 * phase_a + .09 * sin(phase_b)))
            noise = .29 * throat[offset+j] + .071 * air[offset+j]
            out[offset+j] += strength * voiced * (body + noise)
    smear(out, rng, (.009, .026, .043), .079)
    return out


def heart(frames, rng):
    # Two valve closures, a quiet pause, then the next first closure.
    # Include higher body-conducted harmonics so a small speaker carries the
    # rhythm without turning the heartbeat into a sub-bass sine.
    body = band(white(rng, frames), 94, .77)
    lining = band(white(rng, frames), 305, 1.10)
    signal = [0.] * frames
    for offset, low, retain, gain in ((.064, 70, .052, 1.00), (.235, 105, .031, .60),
                                      (.615, 69, .052, .93), (.786, 100, .034, .56)):
        start = round(offset * RATE)
        for j in range(min(frames-start, round(.142 * RATE))):
            t = j / RATE
            age = max(0., t - .004)
            phase = tau * low * (t - .91 * t * t)
            impulse = (.59 * sin(phase) + .268 * sin(2.04 * phase + .33) +
                       .32 * sin(3.20 * phase + .60) + .116 * sin(4.14 * phase + .44))
            texture = .47 * body[start+j] + .28 * lining[start+j]
            attack = ramp(t, 0, .008)
            signal[start+j] += gain * (attack * exp(-age / retain) * (impulse + texture) +
                                       .16 * pulse(t, .012, .026, .068) * lining[start+j])
    return signal


def bell(frames, rng):
    # A single bronze bell clapper hit, not the glass pair. Hum, prime,
    # tierce, quint and nominal are separate metal modes with coupled tails.
    strike = band(white(rng, frames), 5310, .78)
    ratios = ((.495, .14, .35), (1.00, .45, .31), (1.183, .31, .23),
              (1.504, .21, .12), (2.019, .17, .18), (2.497, .091, .08),
              (3.052, .052, .055), (4.188, .029, .05))
    output = [0.] * frames
    pitch = 647
    start = round(.054 * RATE)
    phases = [rng.uniform(0, tau) for _ in ratios]
    for j in range(frames-start):
        t = j / RATE
        modes = sum(weight * exp(-t / life) *
                    (sin(tau * pitch * rel * t + phase) +
                     .118 * sin(tau * (pitch * rel + 3.9 + index * .24) * t + 1.4 * phase))
                    for index, ((rel, weight, life), phase) in enumerate(zip(ratios, phases)))
        output[start+j] = ramp(t, .0, .0026) * (modes + .66 * strike[start+j] * exp(-t / .0041))
    smear(output, rng, (.012, .024, .037, .065), .18)
    return output


def ember(frames, rng):
    # Air moving through embers and irregular sharp snaps from individual
    # pieces of wood. Fractional-time splinters ring very briefly.
    bed = band(white(rng, frames), 450, .68)
    grit = band(white(rng, frames), 2310, .78)
    snap = band(white(rng, frames), 6400, .95)
    out = [.138 * low + .037 * mid for low, mid in zip(bed, grit)]
    events = [(rng.uniform(.04, .90), rng.uniform(.07, .29), rng.uniform(620, 3100)) for _ in range(39)]
    events += [(.104, .50, 1787), (.407, .41, 1251), (.706, .48, 2760)]
    for onset, strength, pitch in events:
        start = round(onset * RATE)
        length = rng.uniform(.004, .017)
        for j in range(min(frames-start, round(length * RATE))):
            t = j / RATE
            chip = .22 * sin(tau * pitch * (t - 10.0*t*t)) + .08 * sin(tau * pitch * 2.46 * t)
            split = 1.45 * snap[start+j] * exp(-t / .00125) + .93 * grit[start+j] * exp(-t / .0028)
            out[start+j] += strength * (1 - exp(-t * 9700)) * (split + chip * exp(-t / .00325))
    return out


def thunder(frames, rng):
    # A bright first crack and several diffuse, late arrivals from different
    # paths. The low rumble is broad noise with a little mid-bass texture,
    # not a detuning oscillator. No hazardous source or recording.
    low = band(white(rng, frames), 88, .71)
    body = band(white(rng, frames), 196, .88)
    rough = band(white(rng, frames), 482, .80)
    split = band(white(rng, frames), 2214, .90)
    out = []
    for i in range(frames):
        t = i / RATE
        decay = max(0., t - .080)
        crack = ramp(t, .078, .083) * exp(-decay / .036)
        growl = .85 * pulse(t, .089, .245, .632) + .62 * pulse(t, .305, .510, .925)
        last = .32 * pulse(t, .576, .716, .970)
        out.append((1.39 * low[i] + .78 * body[i]) * (growl + last) +
                   (.39 * growl + .69 * crack) * rough[i] + .8 * crack * split[i])
    smear(out, rng, (.017, .032, .069), .22)
    return out


def steps(frames, rng):
    # Two distinct heel-to-toe transfers over a dry, textured surface. The
    # second landing is softer; grit doesn't continue into the walking gap.
    sole = band(white(rng, frames), 130, .82)
    tread = band(white(rng, frames), 417, .72)
    ground = band(white(rng, frames), 2570, .94)
    scrape = band(white(rng, frames), 5540, .84)
    result = [0.] * frames
    for onset, weight, pitch in ((.064, 1.0, 118), (.492, .83, 137)):
        start = round(onset * RATE)
        for j in range(min(frames-start, round(RATE * .356))):
            t = j / RATE
            heel = ramp(t, 0, .004) * exp(-t / .029)
            toe = pulse(t, .066, .116, .218)
            pickup = pulse(t, .187, .223, .296)
            slam = .33 * sin(tau * pitch * (t - 2.8*t*t)) * exp(-t / .026)
            rub = (toe * (.76 + .24 * sin(tau * 31 * t)) + .40 * pickup)
            result[start+j] += weight * (heel * (1.32*sole[start+j] + 2.02*tread[start+j] + slam) +
                                         rub * (.63*ground[start+j] + .21*scrape[start+j]))
        for _ in range(9):
            offset = start + round(rng.uniform(.019, .162) * RATE)
            amount = rng.uniform(.09, .24)
            for j in range(min(frames-offset, round(.011 * RATE))):
                t = j / RATE
                result[offset+j] += amount * ground[offset+j] * ramp(t, 0, .0012) * exp(-t / .0025)
    return result


if __name__ == "__main__":
    for label, duration, model, low, high, peak in (
        ("wind", .98, wind, 96, 7850, -4.7),
        ("bird", .88, bird, 420, 10000, -6.2),
        ("heart", .95, heart, 57, 1580, -5.4),
        ("bell", .95, bell, 147, 8460, -6.1),
        ("ember", .97, ember, 120, 8940, -5.1),
        ("thunder", .98, thunder, 58, 5270, -4.5),
        ("steps", .88, steps, 75, 6800, -5.0),
    ):
        master(label, duration, model, low, high, peak)
