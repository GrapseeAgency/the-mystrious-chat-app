#!/bin/bash
# Reopen the exact published parent and output and rerun the native audits only.
# No render, no Blender save, and no review overlay needed.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: verify-native.sh BLENDER EXACT_LAMINA_BLEND NEW_PROOF_DIRECTORY'; exit 2; }
blender="$(realpath "$1")"
parent="$(realpath "$2")"
out="$(realpath -m "$3")"
here="$(cd "$(dirname "$0")" && pwd)"
root="$(dirname "$here")"
[ ! -e "$out" ] || { echo 'Choose a new proof directory'; exit 2; }
echo "e71d66d4eb59a1758d12a4bd0e72c74dbe5db109d71d4b6ef5aefbba478a7d5d  $parent" | sha256sum -c -
echo "2327d539c51ceefd9581ad8e0a6b8eb2711317abb04b2590e208a682279b012b  $root/Magnolia-Spring-Span.blend" | sha256sum -c -
mkdir -p "$out/proof"
cp "$root/spring-span-authoring.json" "$out/"
ln -s "$root/Magnolia-Spring-Span.blend" "$out/Magnolia-Spring-Span.blend"
nim() { "$blender" -b --disable-autoexec -t "${BLENDER_THREADS:-6}" "$parent" --python-exit-code 93 --python "$here/$1" -- "${@:2}"; }
nim check-span.py "$out" "$here/capture" 01
nim check-span.py "$out" "$here/capture" 04
nim lineage.py "$out/proof" "$root/Magnolia-Spring-Span.blend"
echo "Reopened proof reports are in $out/proof."
