#!/usr/bin/env python3
"""Anuxeve's Programmed Foley: physical envelopes and calibrated FFmpeg mastering.

All material is locally synthesized. The sounds suggest a texture; they are not field
recordings, microphone input, or clips sourced from a service.
"""
import argparse
import math
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import wave

RATE = 22050
SINE = 2 * math.pi
SESSIONS = {
    "ember": (.82, "highpass=f=110,lowpass=f=5600,equalizer=f=1880:t=q:w=0.82:g=2.8"),
    "thunder": (.93, "highpass=f=57,lowpass=f=2900,equalizer=f=192:t=q:w=0.82:g=3.8"),
    "steps": (.68, "highpass=f=96,lowpass=f=4200,equalizer=f=617:t=q:w=0.82:g=2.1"),
    "glass": (.78, "highpass=f=100,lowpass=f=6700,equalizer=f=2380:t=q:w=1.2:g=1.7"),
}


def s(hz, t): return math.sin(hz * t * SINE)
def e(t, speed): return math.exp(-t * speed)
def clip(x): return min(1, max(0, x))
def smooth(x):
    a = clip(x)
    return a*a*(3-2*a)


def stems(flavor, duration):
    rng = random.Random("Anuxeve 6.3 / Pressroom / " + flavor)
    inv = [(rng.uniform(.016, .72), rng.uniform(730, 4200), rng.uniform(.09, .53)) for _ in range(25)]
    knocks = ((.031, 170, .73), (.34, 136, 1.0))
    low = grain = overtone = 0.0
    for i in range(round(duration * RATE)):
        t = i / RATE
        noise=rng.uniform(-1,1)
        low += .013*(noise-low)
        grain += .129*(noise-grain)
        overtone += .64*(noise-overtone)
        hiss=noise-overtone
        if flavor == "ember":
            air=.25*grain+.12*hiss+.34*low*s(3.9,t)
            flecks=0.0
            for onset,hz,weight in inv:
                a=t-onset
                if 0 < a < .042:
                    flecks += weight*smooth(a*2800)*e(a,195) * (
                        .66*s(hz*(1-3.5*a),a)+.34*s(hz*1.52,a)+.95*hiss)
            value=air+flecks
        elif flavor == "thunder":
            roll=math.exp(-((t-.19)*6.3)**2)+.70*math.exp(-((t-.46)*5.1)**2)+.19*math.exp(-((t-.73)*6.9)**2)
            gravel=.55*grain*roll+.075*overtone
            base=.17*s(117-26*t,t)+.12*s(84-9*t,t)+1.8*low
            a=t-.105
            snap=.0 if a<0 else smooth(a*210)*e(a,26)*(1.21*grain+.22*hiss+.12*s(490,a))
            value=roll*base+gravel+snap
        elif flavor == "steps":
            value=0.0
            for onset,hz,weight in knocks:
                a=t-onset
                if 0 < a < .3:
                    felt=s(hz-46*a,a)*.53+s(2.32*hz,a)*.21 + .7*grain
                    heel=smooth(a*570)*e(a,25)*felt
                    grit=smooth((a-.042)*210)*e(max(0,a-.042),41)*(1.0*grain+.62*hiss)
                    value += weight*(heel+.74*grit)
        else:
            modes=((.35,1201,3.8),(.22,1961,5.4),(.18,2601,7.0),(.12,3533,9.4),(.09,5289,14.0))
            ring=sum(amplitude*e(t,damping)*s(hz+6*e(t,5.2),t) for amplitude,hz,damping in modes)
            tap=(.16*grain+.12*hiss)*e(t,104)
            value=ring+tap+.10*s(1205,t)*e(t,4.1)
        yield value * smooth(t/.004) * smooth((duration-t)/.075)


def author(cue, output):
    duration, eq = SESSIONS[cue]
    raw = list(stems(cue, duration))
    if max(abs(x) for x in raw) <= 1e-5:
        raise ValueError(cue)
    full = 0.73 * 32767 / max(abs(x) for x in raw)
    with tempfile.TemporaryDirectory(prefix="anuxeve-foley-") as scratch:
        path = Path(scratch)/"physical-stem.wav"
        with wave.open(str(path),"wb") as pcm:
            pcm.setparams((1,2,RATE,0,"NONE","not compressed"))
            pcm.writeframes(b"".join(struct.pack("<h",round(x*full)) for x in raw))
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "1", "-filter_threads", "1",
            "-i", str(path), "-af", eq +
             ",acompressor=threshold=0.26:ratio=2.3:attack=4:release=49:makeup=1.10" +
             ",alimiter=limit=0.63:attack=4:release=44:level=false:latency=true" +
             f",afade=t=out:st={duration-0.060:.3f}:d=0.060",
            "-ar", str(RATE), "-ac","1","-c:a","pcm_s16le",str(output),
        ]
        subprocess.run(command, check=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    for name in SESSIONS:
        author(name, args.output/f"soundword_{name}.wav")
