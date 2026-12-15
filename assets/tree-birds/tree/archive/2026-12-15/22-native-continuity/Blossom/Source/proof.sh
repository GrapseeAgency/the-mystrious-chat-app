#!/usr/bin/env bash
# Start in this delivery folder. Supply the original Petals in Flight release as $3.
# Use a fresh output directory for a repeat render; previously finished stills are reused.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}"; scratch="${2:-scratch}";old="${3:-}"
mkdir -p "$scratch" Proof/{Studio,Portrait,Before}
studio=Yoshino-A-Bud-Becomes-a-Branch.blend
portrait=Yoshino-A-Bud-Becomes-a-Branch-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
case "$stage" in
trial) run "$studio" "$scratch/trial" trial;;
portrait) run "$portrait" Proof/Portrait portrait;;
macro|wall|branch|angles) run "$studio" Proof/Studio "$stage";;
before) run "$studio" Proof/Before before "${old:?supply Petals in Flight}/Yoshino-Petals-in-Flight.blend";;
garden) run "$studio" "$scratch/garden" garden;;
growth) python3 Source/growth.py "$scratch/garden";;
movie) run "$studio" "$scratch/frames" movie;;
encode)
 ffmpeg -loglevel error -y -framerate 10 -i "$scratch/frames/pose-%03d.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-A-Bud-Becomes-a-Branch.mp4
 python3 Source/decode.py Proof/Yoshino-A-Bud-Becomes-a-Branch.mp4 Proof/Motion-readback.json "$scratch/frames";;
stills) for stage in macro before wall branch portrait angles; do bash Source/proof.sh "$stage" "$scratch" "$old";done;;
all) for stage in stills movie encode garden growth; do bash Source/proof.sh "$stage" "$scratch" "$old";done;;
*) echo 'Unknown proof stage.' >&2;exit 4;;
esac
