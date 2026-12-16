#!/bin/bash
# Run with Blender 4.3.2 and Python, numpy, Pillow, ffmpeg, fontconfig and node sharp.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: reproduce.sh BLENDER EXACT_IMPRINT_BLEND OUTPUT_DIRECTORY'; exit 2; }
blender="$(realpath "$1")";p="$(realpath "$2")";out="$(realpath -m "$3")"
here="$(cd "$(dirname "$0")" && pwd)"
[ ! -e "$out/Magnolia-Lamina.blend" ]
mkdir -p "$out"/{source,proof,baseline,renders}
cp "$here"/{*.py,*.cjs,reference-notes.md,reproduce.sh} "$out/source/"
cp "$here/../review-settings.json" "$out/"
cp "$here/../renders/Verge-Front.png" "$out/renders/"
cp -R "$here/capture" "$out/source/"
nim() { local file="$1"; shift; "$blender" -b --disable-autoexec -t "${BLENDER_THREADS:-6}" "$file" --python-exit-code 93 --python "$here/$1" -- "${@:2}"; }
nim "$p" author.py "$here/capture" "$out"
m="$out/Magnolia-Lamina.blend"
nim "$p" check-leaves.py 01 "$out"
nim "$p" check-leaves.py 04 "$out"
nim "$p" lineage.py "$out/proof" "$m"
for mode in close baseline motion; do
 [ "$mode" = close ] && b="$m" && folder=renders && view=close && args="Folded Easing Lamina Broadening Underside Last-Green Autumn-Blade Old-Leaves-On-Ground Small-Shoot First-Leaf-Set First-Canopy Bare-Again Year-Two-Spring Later-Canopy Crown-Bloom Crown-Summer Crown-Autumn Crown-Winter Phone-First Phone-Form Phone-Blossom Phone-Autumn Phone-Winter"
 [ "$mode" = baseline ] && b="$p" && folder=baseline && view=close && args="Lamina Broadening First-Canopy Autumn-Blade"
 [ "$mode" = motion ] && b="$m" && folder=renders && view=motion && args="Open-995 Open-996 Open-997 Open-998 Open-999 Open-1000 Open-1001 Open-1002 Open-1003"
 for key in $args; do nim "$b" photograph.py "$out/$folder" "$out" "$view" "$key";done
done
mv "$out"/renders/*.json "$out/proof/"
node "$out/source/profile.cjs"
python "$out/source/review.py"
echo "Reviewed scene, proof and media are in $out. Saved byte identity is only asserted for the original archived master."
