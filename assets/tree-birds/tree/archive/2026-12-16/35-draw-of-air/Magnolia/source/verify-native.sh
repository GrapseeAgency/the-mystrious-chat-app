#!/bin/bash
# Reopen the exact archived masters and run the stored native proof. No renders.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: verify-native.sh BLENDER EXACT_SPRING_SPAN_BLEND NEW_PROOF_DIRECTORY'; exit 2; }
blender="$(realpath "$1")";parent="$(realpath "$2")";out="$(realpath -m "$3")"
here="$(cd "$(dirname "$0")"&&pwd)"
root="$(dirname "$here")"
[ ! -e "$out" ] || { echo 'Choose a new proof directory'; exit 2; }
echo "2327d539c51ceefd9581ad8e0a6b8eb2711317abb04b2590e208a682279b012b  $parent" | sha256sum -c -
want="$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["master_SHA256"])' "$root/draw-of-air-authoring.json")"
echo "$want  $root/Magnolia-Draw-of-Air.blend" | sha256sum -c -
mkdir -p "$out/proof"
cp "$root/draw-of-air-authoring.json" "$out/"
ln -s "$root/Magnolia-Draw-of-Air.blend" "$out/Magnolia-Draw-of-Air.blend"
nim() { "$blender" -b --disable-autoexec -t "${BLENDER_THREADS:-6}" "$parent" --python-exit-code 93 --python "$here/$1" -- "${@:2}"; }
nim check-native.py "$out" "$here/capture" 01
nim check-native.py "$out" "$here/capture" 04
nim lineage.py "$out/proof" "$root/Magnolia-Draw-of-Air.blend"
echo "Reopened proof reports in $out/proof."
