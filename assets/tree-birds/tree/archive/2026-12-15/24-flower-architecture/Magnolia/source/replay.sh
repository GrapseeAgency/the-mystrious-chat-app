#!/usr/bin/env bash
set -euo pipefail
D=$(cd -- "$(dirname -- "$0")" && pwd)
O=$(mkdir -p "${1:-replay-ivory}"; cd "${1:-replay-ivory}" && pwd)
: "${SILVER:?Give the published Silver Skin archive folder in SILVER}"
INPUT="$SILVER/Magnolia-Silver-Skin.blend"
BLENDER=${BLENDER:-blender}
mkdir -p "$O"/{renders,baseline,proof,source}
run(){
 "$BLENDER" -b -t "${THREADS:-6}" --disable-autoexec "$1" --python-exit-code 1 -P "$D/$2" -- "${@:3}"
}
if [ -z "${MASTER:-}" ]; then
 MASTER="$O/Magnolia-Ivory-Rims.blend"
 run "$INPUT" rims.py "$O"
elif [ "$(realpath "$MASTER")" != "$O/Magnolia-Ivory-Rims.blend" ];then
 cp -- "$MASTER" "$O/Magnolia-Ivory-Rims.blend"
fi
python3 "$D/stage.py" "$SILVER" "$O"
run "$INPUT" rimproof.py "$O/proof" "$MASTER"
run "$INPUT" lineage.py "$O/proof" "$MASTER" 978 1144 1145 1326 472 481 489 2682 9617 9721 9826 9904
run "$INPUT" photograph.py "$O/baseline" close April-475 April-481 April-489
run "$MASTER" photograph.py "$O/renders" close April-475 April-481 April-489
run "$MASTER" photograph.py "$O/renders" story Winter-Coat April-472 April-477 April-479 April-482 April-484 April-486 April-491 Early-Flower Orchard-Bloom
run "$MASTER" photograph.py "$O/renders" portrait Phone-Bloom
for p in "$O"/baseline/*.json; do n=${p##*/}; mv -- "$p" "$O/proof/Photo-${n%.json}-Silver-Skin.json"; done
for p in "$O"/renders/*.json; do n=${p##*/}; mv -- "$p" "$O/proof/Photo-$n"; done
cp "$D"/{media.py,profile.cjs,portable.py} "$O/source/"
cp "$D"/../storyboard.json "$O/"
python3 "$O/source/portable.py"
node "$O/source/profile.cjs"
python3 "$O/source/media.py"
