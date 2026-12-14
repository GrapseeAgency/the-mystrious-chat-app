#!/bin/bash
# Start in the delivery folder with the previous A Flower Opens package at $3.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}";old="${3:-}"
mkdir -p "$scratch" Proof/{Studio,Portrait,Before}
studio=Yoshino-Winter-Wood.blend
portrait=Yoshino-Winter-Wood-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == macro ]];then
 run "$studio" Proof/Studio terminal 720 540 15 1567 1607 1623 1627 1629 1632 1634 1636 1640 1654
 run "$studio" Proof/Studio scar 720 540 15 1522 1542 1567 1627
 run "$studio" Proof/Studio axil 720 540 15 1567 1627
 run "$studio" Proof/Studio seam 720 540 15 1645 1702
fi
if [[ "$stage" == all || "$stage" == compare ]];then
 for row in 'terminal 1567 1627' 'scar 1567' 'axil 1627'; do
  "$BLENDER" -b "$studio" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/compare.py -- "${old:?supply A Flower Opens}/Yoshino-A-Flower-Opens.blend" Proof/Before 720 540 15 $row
 done
fi
if [[ "$stage" == all || "$stage" == stills ]];then
 run "$studio" Proof/Studio tip 540 405 8 1327 1391 1403 1456 1522 1567 1623 1702
 run "$studio" Proof/Studio wall 500 600 6 22 442 1072 1382 1522 1702
 run "$portrait" Proof/Portrait profile 390 844 6 489 1382 1702
fi
if [[ "$stage" == all || "$stage" == movie ]];then
 run "$studio" "$scratch/0" terminal 448 336 6 1567:1607:4 1607:1659:1 1659:1702:3 1702
 ffmpeg -loglevel error -y -framerate 10 -pattern_type glob -i "$scratch/*/*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-Winter-Wood.mp4
 python3 Source/decode.py Proof/Yoshino-Winter-Wood.mp4 Proof/Motion-readback.json "$scratch"
fi

