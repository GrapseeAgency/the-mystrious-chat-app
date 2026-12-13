#!/usr/bin/env bash
# One native Cycles process at a time. Start in a fresh release folder.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}";old="${3:-}"
mkdir -p "$scratch" Proof/{Studio,Portrait,Before}
studio=Yoshino-A-Flower-Opens.blend
portrait=Yoshino-A-Flower-Opens-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == macro ]];then
 run "$studio" Proof/Studio cup 600 450 15 1358 1362 1366 1370 1374 1378 1382 1390 1396
 run "$studio" Proof/Studio side 600 450 15 1362 1370 1378 1382 1390 1396
 run "$studio" Proof/Studio heart 600 450 15 1366 1374 1382 1390
 run "$studio" Proof/Studio whorl 600 450 15 1382
fi
if [[ "$stage" == all || "$stage" == compare ]];then
 for row in 'cup 1366 1382' 'side 1382' 'heart 1382';do
  "$BLENDER" -b "$studio" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/compare.py -- "${old:?supply Bark and Wood}/Yoshino-Bark-and-Wood.blend" Proof/Before 600 450 15 $row
 done
fi
if [[ "$stage" == all || "$stage" == stills ]];then
 run "$studio" Proof/Studio wall 500 600 6 22 442 1072 1382 1522 1702
 run "$portrait" Proof/Portrait profile 390 844 6 489 1382 1702
fi
if [[ "$stage" == all || "$stage" == movie ]];then
 run "$studio" "$scratch/0" cup 416 312 6 1358:1397:1
 run "$studio" "$scratch/1" side 416 312 6 1362:1392:1
 run "$studio" "$scratch/2" heart 416 312 6 1369:1390:1
 ffmpeg -loglevel error -y -framerate 10 -pattern_type glob -i "$scratch/*/*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-A-Flower-Opens.mp4
 python3 Source/decode.py Proof/Yoshino-A-Flower-Opens.mp4 Proof/Motion-readback.json "$scratch"
fi
