#!/bin/bash
# Run in the staged release folder; $2 is the frozen Cork Lines folder.
set -euo pipefail
: "${BLENDER:=blender}" "${THREADS:=4}"
old="${2:-../23-living-surfaces/Blossom}"
scratch="${3:-scratch}"
new=Yoshino-Rootflare.blend
profile=Yoshino-Rootflare-Profile.blend
run() { "$BLENDER" -b "$1" --disable-autoexec -t "$THREADS" --python-exit-code 7 -P "$2" -- "${@:3}"; }
case "${1:-all}" in
before)run "$old/Yoshino-Cork-Lines.blend" Source/views.py Proof/Before before;;
studio)run "$new" Source/views.py Proof/Studio studio;;
portrait)run "$profile" Source/views.py Proof/Portrait portrait;;
motion|motion-root)run "$new" Source/views.py "$scratch/$1" "$1";;
contacts)
 run "$new" Source/contacts.py "$old/Yoshino-Cork-Lines.blend" Proof/Contacts.json
 run "$profile" Source/contacts.py "$old/Yoshino-Cork-Lines-Profile.blend" Proof/Contacts-Profile.json
 run "$new" Source/solid.py Proof/Contacts.json Proof/Solid.json
 run "$profile" Source/solid.py Proof/Contacts-Profile.json Proof/Solid-Profile.json;;
encode)python3 Source/encode.py Proof "$scratch";;
all)
 for m in contacts before studio portrait motion motion-root encode;do bash Source/proof.sh "$m" "$old" "$scratch";done;;
*) exit 2;;
esac
