#!/bin/bash
# Start in this release folder with two verified archive parents beside it.
set -euo pipefail
: "${BLENDER:=blender}" "${THREADS:=4}"
old="${2:-../22-native-continuity/Blossom}"
scratch="${3:-scratch}"
studio=Yoshino-Cork-Lines.blend
portrait=Yoshino-Cork-Lines-Profile.blend
run() { "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P "$2" -- "${@:3}"; }
case "${1:-all}" in
before) run "$old/Yoshino-A-Bud-Becomes-a-Branch.blend" Source/views.py Proof/Before before;;
portrait) run "$portrait" Source/views.py Proof/Portrait portrait;;
studio) run "$studio" Source/views.py Proof/Studio studio;;
motion|motion-bark) run "$studio" Source/views.py "$scratch/$1" "$1";;
encode) python3 Source/encode.py Proof "$scratch";;
readback) 
 run "$studio" Source/readback.py "$old/Yoshino-A-Bud-Becomes-a-Branch.blend" Proof/Numeric.json
 run "$portrait" Source/readback.py "$old/Yoshino-A-Bud-Becomes-a-Branch-Profile.blend" Proof/Numeric-Profile.json;;
all)
 for m in readback before studio portrait motion motion-bark encode;do bash Source/proof.sh "$m" "$old" "$scratch";done;;
*) exit 2;;
esac
