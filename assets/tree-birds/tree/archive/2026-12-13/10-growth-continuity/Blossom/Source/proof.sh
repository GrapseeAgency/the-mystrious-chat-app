#!/usr/bin/env bash
# One Cycles process at a time. Use a fresh destination each time you change the tree.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}"
mkdir -p "$scratch" Proof/{Studio,Portrait}
studio=Yoshino-Orchard-Years.blend
portrait=Yoshino-Orchard-Years-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == cover ]]; then
 run "$studio" Proof/Studio wall 500 600 6 22 232 442 652 862 1072 1282 1382
fi
if [[ "$stage" == all || "$stage" == movie ]]; then
 run "$studio" "$scratch" wall 350 420 3 1:1327:9 1327:1702:6 1702
 ffmpeg -loglevel error -y -framerate 12 -pattern_type glob -i "$scratch/wall-*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-Orchard-Years.mp4
 python3 Source/decode.py Proof/Yoshino-Orchard-Years.mp4 Proof/Motion-readback.json "$scratch"
fi
if [[ "$stage" == all || "$stage" == stills ]]; then
 run "$studio" Proof/Studio follow 560 672 7 1 15 319 510 742 950
 run "$studio" Proof/Studio wall 500 600 6 1403 1456 1522 1567 1702
 run "$portrait" Proof/Portrait profile 390 844 6 742 1382 1702
fi

