#!/usr/bin/env bash
# From the Late Light folder, use a fresh scratch directory. One Blender instance at a time.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}"
mkdir -p "$scratch" Proof/{Studio,Detail,Portrait}
studio=Yoshino-Late-Light.blend
portrait=Yoshino-Late-Light-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == cover ]]; then
 run "$studio" Proof/Studio follow 560 672 7 440 15 232 580
 run "$studio" Proof/Detail petal 640 480 11 440
 run "$studio" Proof/Detail fruit 640 480 11 514
fi
if [[ "$stage" == all || "$stage" == movie ]]; then
 run "$studio" "$scratch" follow 350 420 3 1:385:6 385:425:8 425:481:4 481:553:8 553:601:4 601:761:8 760
 ffmpeg -loglevel error -y -framerate 12 -pattern_type glob -i "$scratch/follow-*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-Late-Light.mp4
 python3 Source/decode.py Proof/Yoshino-Late-Light.mp4 Proof/Motion-readback.json "$scratch"
fi
if [[ "$stage" == all || "$stage" == stills ]]; then
 run "$studio" Proof/Studio follow 560 672 7 1 129 195 307 461 514 625 681
 run "$studio" Proof/Detail petal 640 480 11 420 451
 run "$studio" Proof/Detail fruit 640 480 11 481
 run "$studio" Proof/Detail spray 640 480 11 440
 run "$portrait" Proof/Portrait profile 390 844 6 228 440 514
fi
