#!/usr/bin/env bash
# Run in the release directory. Use fresh directories for each change.
# Single Blender process at a time; high-res stills do not enter the video sequence.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}";old="${3:-}"
mkdir -p "$scratch" Proof/{Studio,Portrait,Before}
studio=Yoshino-Two-Summers.blend
portrait=Yoshino-Two-Summers-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == macro ]];then
 run "$studio" Proof/Studio tip 600 450 8 1327 1391 1403 1456 1522 1567 1623 1702
 run "$studio" Proof/Studio fork 600 450 8 1382 1567 1623 1650
 run "$studio" Proof/Studio stem 600 450 8 1072 1382 1567 1702
fi
if [[ "$stage" == all || "$stage" == compare ]];then
 "$BLENDER" -b "$studio" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/compare.py -- "${old:?supply the parent directory}/Yoshino-Orchard-Years.blend" Proof/Before 600 450 8 1456 1567 1623 1702
 "$BLENDER" -b "$studio" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/compare.py -- "${old:?supply the parent directory}/Yoshino-Orchard-Years.blend" Proof/Before 600 450 8 fork 1567 1623
fi
if [[ "$stage" == all || "$stage" == stills ]];then
 run "$studio" Proof/Studio wall 500 600 6 22 442 1072 1382 1456 1522 1567 1623 1702
 run "$portrait" Proof/Portrait profile 390 844 6 1382 1456 1702
fi
if [[ "$stage" == all || "$stage" == movie ]];then
 run "$studio" "$scratch" tip 416 312 3 1327:1702:4 1702
 ffmpeg -loglevel error -y -framerate 10 -pattern_type glob -i "$scratch/tip-*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-Two-Summers.mp4
 python3 Source/decode.py Proof/Yoshino-Two-Summers.mp4 Proof/Motion-readback.json "$scratch"
fi
