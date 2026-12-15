#!/usr/bin/env bash
set -euo pipefail
D=$(cd -- "$(dirname -- "$0")" && pwd)
O=$(mkdir -p "${1:-replay-magnolia}"; cd "${1:-replay-magnolia}" && pwd)
: "${INPUT:?Give the pinned Magnolia-First-Wood.blend in INPUT}"
BLENDER=${BLENDER:-blender}
mkdir -p "$O"/{baseline,renders,proof}
run() {
   "$BLENDER" -b -t "${THREADS:-6}" --disable-autoexec "$1" --python-exit-code 1 -P "$D/$2" -- "${@:3}"
}
if [ -z "${MASTER:-}" ]; then
   MASTER="$O/Magnolia-Silver-Skin.blend"
   run "$INPUT" cortex.py "$O"
fi
run "$INPUT" readback.py "$O/proof" "$MASTER" 978 1069 1144 1145 1326 3516 9617 9721 9826 9904
run "$INPUT" lenses.py "$O/baseline" native Soft Bark-First Bark-Year2 Young-Fork Silver-Fork
run "$MASTER" lenses.py "$O/renders" native Soft Bark-First Bark-Year2 Young-Fork Silver-Fork
run "$MASTER" lenses.py "$O/renders" story Pioneer Sapling Sheath Below Year2
run "$MASTER" lenses.py "$O/renders" trial Phone-Winter
