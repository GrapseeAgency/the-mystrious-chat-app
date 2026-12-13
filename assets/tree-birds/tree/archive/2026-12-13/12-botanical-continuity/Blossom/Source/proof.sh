#!/usr/bin/env bash
# One native Cycles process at a time. Start in a fresh release folder.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}";old="${3:-}"
mkdir -p "$scratch" Proof/{Studio,Portrait,Before}
studio=Yoshino-A-Single-Leaf.blend
portrait=Yoshino-A-Single-Leaf-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == macro ]];then
 run "$studio" Proof/Studio fan 600 450 7 1407 1411 1417 1456 1499 1518 1525 1530
 run "$studio" Proof/Studio blade 600 450 7 1433 1456 1518
 run "$studio" Proof/Studio grass 600 450 7 1542
 run "$studio" Proof/Studio floor 600 450 7 1542
fi
if [[ "$stage" == all || "$stage" == compare ]];then
 for row in 'fan 1456 1518' 'grass 1542';do
  "$BLENDER" -b "$studio" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/compare.py -- "${old:?supply the Two Summers directory}/Yoshino-Two-Summers.blend" Proof/Before 600 450 7 $row
 done
fi
if [[ "$stage" == all || "$stage" == stills ]];then
 run "$studio" Proof/Studio wall 500 600 6 22 442 1072 1382 1456 1522 1567 1702
 run "$portrait" Proof/Portrait profile 390 844 6 1456 1522 1702
fi
if [[ "$stage" == all || "$stage" == movie ]];then
 run "$studio" "$scratch" fan 416 312 3 1403:1532:2
 run "$studio" "$scratch" grass 416 312 3 1532:1548
 ffmpeg -loglevel error -y -framerate 10 -pattern_type glob -i "$scratch/*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-A-Single-Leaf.mp4
 python3 Source/decode.py Proof/Yoshino-A-Single-Leaf.mp4 Proof/Motion-readback.json "$scratch"
fi
