#!/usr/bin/env bash
set -euo pipefail
D=$(cd -- "$(dirname -- "$0")" && pwd)
O=$(mkdir -p "${1:-replay-magnolia}"; cd "${1:-replay-magnolia}" && pwd)
: "${INPUT:?Give the pinned Magnolia-First-Wood.blend in INPUT}"
BLENDER=${BLENDER:-blender}
mkdir -p "$O"/{baseline,renders,proof,source}
run() {
   "$BLENDER" -b -t "${THREADS:-6}" --disable-autoexec "$1" --python-exit-code 1 -P "$D/$2" -- "${@:3}"
}
if [ -z "${MASTER:-}" ]; then
   MASTER="$O/Magnolia-Silver-Skin.blend"
   run "$INPUT" cortex.py "$O"
elif [ "$(realpath "$MASTER")" != "$O/Magnolia-Silver-Skin.blend" ]; then
   cp -- "$MASTER" "$O/Magnolia-Silver-Skin.blend"
fi
run "$INPUT" readback.py "$O/proof" "$MASTER" 978 1069 1144 1145 1326 3516 9617 9721 9826 9904
run "$INPUT" lenses.py "$O/baseline" native Soft Bark-First Bark-Year2 Young-Fork Silver-Fork
run "$MASTER" lenses.py "$O/renders" native Soft Bark-First Bark-Year2 Young-Fork Silver-Fork
run "$MASTER" lenses.py "$O/renders" story Pioneer Sapling Sheath Below Year2 Year4 Year7 Year12 Year16 Year23 Crown-Fork Silver-Collar Opening-Cup Bloom Summer Autumn Winter
run "$MASTER" lenses.py "$O/renders" portrait Phone-Begin Phone-Young Phone-Form Phone-Bloom Phone-Summer Phone-Autumn Phone-Winter
cp "$D"/{assemble.py,profile.cjs,portable.py} "$O/source/"
cp "$D"/../storyboard.json "$O/"
cp "$D"/../renders/Verge-Front.png "$O/renders/"
for p in "$O"/baseline/*.json; do
   n=${p##*/}
   mv -- "$p" "$O/proof/${n%.json}-First-Wood.json"
done
mv -- "$O"/renders/*.json "$O/proof/"
python3 "$O/source/portable.py"
node "$O/source/profile.cjs"
python3 "$O/source/assemble.py"
