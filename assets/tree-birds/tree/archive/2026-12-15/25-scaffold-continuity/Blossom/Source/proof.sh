#!/bin/bash
# Start in the delivery folder; $2 selects the exact Rootflare predecessor.
set -euo pipefail
: "${BLENDER:=blender}" "${THREADS:=4}"
old="${2:-../24-rootflare/Blossom}"
scratch="${3:-scratch}"
new=Yoshino-Living-Forks.blend
profile=Yoshino-Living-Forks-Profile.blend
run() { "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P "$2" -- "${@:3}"; }
case "${1:-all}" in
before)run "$old/Yoshino-Rootflare.blend" Source/views.py Proof/Before before;;
studio)run "$new" Source/views.py Proof/Studio studio;;
portrait)run "$profile" Source/views.py Proof/Portrait portrait;;
motion|motion-fork)run "$new" Source/views.py "$scratch/$1" "$1";;
audit)
 run "$new" Source/audit.py "$old/Yoshino-Rootflare.blend" Proof/Studio-Source.json Proof/Audit.json
 run "$profile" Source/audit.py "$old/Yoshino-Rootflare-Profile.blend" Proof/Profile-Source.json Proof/Audit-Profile.json
 run "$new" Source/endpoints.py "$old/Yoshino-Rootflare.blend" Proof/Endpoints.json;;
encode)python3 Source/encode.py Proof "$scratch";;
all)
 for m in audit before studio portrait motion motion-fork encode;do bash Source/proof.sh "$m" "$old" "$scratch";done;;
*) exit 2;;
esac
