#!/bin/bash
# Blender 4.3.2, plus Python, numpy, Pillow, ffmpeg, fontconfig and node sharp.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: reproduce.sh BLENDER EXACT_LAMINA_BLEND OUTPUT_DIRECTORY'; exit 2; }
blender="$(realpath "$1")";p="$(realpath "$2")";out="$(realpath -m "$3")"
here="$(cd "$(dirname "$0")" && pwd)"
[ ! -e "$out/Magnolia-Spring-Span.blend" ]
mkdir -p "$out"/{source,proof,baseline,renders}
cp "$here"/{*.py,*.cjs,reference-notes.md,reproduce.sh} "$out/source/"
cp "$here/../review-settings.json" "$out/"
cp "$here/../renders/Verge-Front.png" "$out/renders/"
cp -R "$here/capture" "$out/source/"
nim() { local file="$1"; shift; "$blender" -b --disable-autoexec -t "${BLENDER_THREADS:-6}" "$file" --python-exit-code 93 --python "$here/$1" -- "${@:2}"; }
nim "$p" author.py "$out"
m="$out/Magnolia-Spring-Span.blend"
nim "$p" check-span.py "$out" "$here/capture" 01
nim "$p" check-span.py "$out" "$here/capture" 04
nim "$p" lineage.py "$out/proof" "$m"
for mode in close baseline motion; do
 [ "$mode" = close ] && b="$m" && folder=renders && view=close && args="Nursery-First Middle-Opening Middle-Full Older-Opening Older-Full Mature-Opening Mature-Settling Mature-Full Trained-Opening First-Shoot First-Leaf First-Rest Second-Growth Middle-Crown Crown-Bloom Crown-Opening Crown-Summer Crown-Autumn Crown-Winter Phone-First Phone-Form Phone-Blossom Phone-Opening Phone-Autumn Phone-Winter"
 [ "$mode" = baseline ] && b="$p" && folder=baseline && view=close && args="Middle-Opening Older-Opening Mature-Opening Trained-Opening"
 [ "$mode" = motion ] && b="$m" && folder=renders && view=motion && args="Ease-8 Ease-9 Ease-10 Ease-11 Ease-12 Ease-13 Ease-14 Ease-15 Ease-16"
 for key in $args; do nim "$b" photos.py "$out/$folder" "$out" "$here/capture" "$view" "$key";done
done
mv "$out"/renders/*.json "$out/proof/"
node "$out/source/profile.cjs"
python "$out/source/review.py"
echo "Reviewed scene, proof and media are in $out. Saved byte identity is only asserted for the exact original archived scene."
