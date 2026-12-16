#!/bin/bash
# Rebuild only the additive geometry node layer from the exact source.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: reproduce.sh BLENDER EXACT_SPRING_SPAN_BLEND NEW_DIRECTORY'; exit 2; }
blender="$(realpath "$1")";parent="$(realpath "$2")";out="$(realpath -m "$3")"
here="$(cd "$(dirname "$0")"&&pwd)"
[ ! -e "$out" ] || { echo 'Choose a new output directory'; exit 2; }
echo "2327d539c51ceefd9581ad8e0a6b8eb2711317abb04b2590e208a682279b012b  $parent" | sha256sum -c -
mkdir -p "$out"
"$blender" -b --disable-autoexec -t "${BLENDER_THREADS:-6}" "$parent" --python-exit-code 93 --python "$here/author.py" -- "$here/capture" "$out"
echo "The new Blender scene and authoring receipt are in $out. Byte identity is only asserted for the archived master."
