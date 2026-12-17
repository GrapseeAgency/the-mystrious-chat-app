#!/bin/bash
# Read only: the parent and the archived reproduction are never saved.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: verify.sh BLENDER EXACT_DRAW_OF_AIR NEW_PROOF_DIRECTORY'; exit 2; }
here="$(cd "$(dirname "$0")"&&pwd)"
archive="$(dirname "$here")"
blender="$(realpath "$1")"; parent="$(realpath "$2")"; output="$(realpath -m "$3")"
[ ! -e "$output" ] || { echo 'Use a new proof directory'; exit 3; }
(cd "$archive"; sha256sum -c SHA256SUMS)
echo "d388fdc892ac5a4b4788e15e1e4d30160eaa7dce89cb6b3ff984edfc2593deb1  $parent" | sha256sum -c -
mkdir -p "$output"
for tag in 01 04;do
 "$blender" -b -t "${BLENDER_THREADS:-4}" --disable-autoexec "$parent" --python-exit-code 95 -P "$here/continuity.py" -- "$archive/Magnolia-From-the-Ground-Reproduced.blend" "$output" "$tag"
done
