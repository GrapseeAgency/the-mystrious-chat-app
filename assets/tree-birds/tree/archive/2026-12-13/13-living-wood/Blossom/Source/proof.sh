#!/usr/bin/env bash
# One native Cycles process at a time. Start in a fresh release folder.
set -eu
: "${BLENDER:=blender}" "${THREADS:=3}"
stage="${1:-all}";scratch="${2:-scratch/movie}";old="${3:-}"
mkdir -p "$scratch" Proof/{Studio,Portrait,Before}
studio=Yoshino-Bark-and-Wood.blend
portrait=Yoshino-Bark-and-Wood-Profile.blend
run(){ "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/expose.py -- "${@:2}"; }
if [[ "$stage" == all || "$stage" == macro ]];then
 run "$studio" Proof/Studio lower 600 450 14 480 488 494 523 540 565 620 642 749 836
 run "$studio" Proof/Studio larger 600 450 14 904 914 970 1084 1189 1382
 run "$studio" Proof/Studio first 600 450 14 84 121 238
fi
if [[ "$stage" == all || "$stage" == compare ]];then
 for row in 'lower 494 642 836' 'larger 970';do
  "$BLENDER" -b "$studio" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P Source/compare.py -- "${old:?supply A Single Leaf}/Yoshino-A-Single-Leaf.blend" Proof/Before 600 450 14 $row
 done
fi
if [[ "$stage" == all || "$stage" == stills ]];then
 run "$studio" Proof/Studio wall 500 600 6 22 442 1072 1382 1522 1702
 run "$portrait" Proof/Portrait profile 390 844 6 489 1382 1702
fi
if [[ "$stage" == all || "$stage" == movie ]];then
 run "$studio" "$scratch/0" lower 416 312 5 455 461 466 470 475 479 482 484 485 486 487 488 489 490 491 492 493 494 495 496 497 498 499 500 502 506 509 512 515 519 523 527 531 535 539 543 549 555 561 573 587 600 613 623 632 639 648 657 665 675 690 711 729 747 769 789 805 822
 run "$studio" "$scratch/1" larger 416 312 5 887 892 896 899 902 903 904 905 906 907 908 909 910 911 912 913 914 915 916 918 920 924 929 934 939 944 951 957 962 970 978 988 1005 1025 1045 1060 1070 1084 1114 1134 1154 1189
 ffmpeg -loglevel error -y -framerate 10 -pattern_type glob -i "$scratch/*/*.png" -an -c:v libx264 -threads 2 -preset medium -pix_fmt yuv420p -crf 13 -movflags +faststart Proof/Yoshino-Bark-and-Wood.mp4
 python3 Source/decode.py Proof/Yoshino-Bark-and-Wood.mp4 Proof/Motion-readback.json "$scratch"
fi
