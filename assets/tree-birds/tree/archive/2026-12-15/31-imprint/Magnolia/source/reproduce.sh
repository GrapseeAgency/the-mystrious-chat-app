#!/bin/bash
# Blender 4.3.2. Run in an ordinary local editable working directory.
set -euo pipefail
[ "$#" -eq 3 ] || { echo 'usage: reproduce.sh BLENDER EXACT_AFTERLIGHT_BLEND OUTPUT_DIRECTORY'; exit 2; }
blender="$(realpath "$1")";p="$(realpath "$2")";out="$(realpath -m "$3")"
here="$(cd "$(dirname "$0")" && pwd)"
[ ! -e "$out/Magnolia-Imprint.blend" ]
mkdir -p "$out"/{source,proof,baseline,renders}
cp "$here"/{*.py,*.cjs,reference-notes.md,reproduce.sh} "$out/source/"
cp "$here/../review-settings.json" "$out/"
cp "$here/../renders/Verge-Front.png" "$out/renders/"
cp -R "$here/capture" "$out/source/"
nim() { local file="$1"; shift; "$blender" -b --disable-autoexec -t "${BLENDER_THREADS:-6}" "$file" --python-exit-code 93 --python "$here/$1" -- "${@:2}"; }
nim "$p" imprint.py "$here/capture" "$out"
m="$out/Magnolia-Imprint.blend"
nim "$m" readback.py "$out"
mv "$out/scar-readback.json" "$out/proof/"
nim "$p" lineage.py "$out/proof" "$m"
for mode in close baseline motion; do
 [ "$mode" = close ] && b="$m" && folder=renders && view=close && args="First-Shoot First-Summer Early-Crown Middle-Crown Crown-Bloom Crown-Summer Crown-Autumn Crown-Winter New-Skin First-Bare First-Handoff First-Renewal Early-Bark Middle-Bark Old-Scar Old-After Tepal-and-Twig Tepal-Previous Trained-Scar Trained-Bloom Trace-Face Phone-First Phone-Form Phone-Blossom Phone-Autumn Phone-Winter"
 [ "$mode" = baseline ] && b="$p" && folder=baseline && view=close && args="First-Bare First-Handoff Old-Scar Trained-Scar Trace-Face"
 [ "$mode" = motion ] && b="$m" && folder=renders && view=motion && args="Cross-1140 Cross-1141 Cross-1142 Cross-1143 Cross-1144 Cross-1145 Cross-1146 Cross-1147 Cross-1148 Cross-1149"
 for key in $args; do nim "$b" lenses.py "$out/$folder" "$out" "$view" "$key"; done
done
mv "$out"/renders/*.json "$out/proof"
node "$out/source/profile.cjs"
python "$out/source/review.py"
echo "Review, editable and checks are in $out. Save byte identity is only asserted for the archived scene."
