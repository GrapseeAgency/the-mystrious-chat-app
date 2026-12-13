#!/usr/bin/env bash
# Direct Cycles frame study. No artificial inbetweens, crops, stock footage, or 2D cutouts.
# Run from project root; use an empty scratch directory for a fresh release.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
scratch="${1:?supply a scratch directory}"; mkdir -p "$scratch"
"$BLENDER" -b Yoshino-First-Branches.blend --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "$scratch" follow 340 408 3 1:250:4 253:385:5 385:760:8 760
ffmpeg -v error -y -framerate 14 -pattern_type glob -i "$scratch/follow-*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 14 -movflags +faststart Proof/Yoshino-First-Branches.mp4
python3 Source/decode.py Proof/Yoshino-First-Branches.mp4 Proof/Motion-readback.json "$scratch"
