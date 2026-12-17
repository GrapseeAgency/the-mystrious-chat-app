#!/bin/bash
# Create a fresh Blender file from the same documented artist recipe. It need not serialize byte-identically.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: reproduce.sh BLENDER EXACT_DRAW_OF_AIR NEW_OUTPUT_DIRECTORY'; exit 2; }
here="$(cd "$(dirname "$0")"&&pwd)"
blender="$(realpath "$1")"; parent="$(realpath "$2")"; output="$(realpath -m "$3")"
[ ! -e "$output" ] || { echo 'Use a new output directory'; exit 3; }
echo "d388fdc892ac5a4b4788e15e1e4d30160eaa7dce89cb6b3ff984edfc2593deb1  $parent" | sha256sum -c -
mkdir -p "$output"
"$blender" -b -t "${BLENDER_THREADS:-4}" --disable-autoexec "$parent" --python-exit-code 95 -P "$here/reauthor.py" -- "$output/Magnolia-From-the-Ground-Reproduced.blend"
