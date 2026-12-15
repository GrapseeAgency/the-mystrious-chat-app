#!/usr/bin/env bash
# Fresh-room recipe. Set PARENT to the published Silk folder, OUTPUT to a
# new directory and B to the official Blender 4.3.2 executable with OIDN.
set -euo pipefail
: "${PARENT:?Supply the Silk checkpoint directory}" "${OUTPUT:?Choose an empty new directory}"
src=$(cd "$(dirname "$0")" && pwd)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=6 OIDN_NUM_THREADS=4 MALLOC_ARENA_MAX=2
b=${B:-blender}
run() {
  scene=$1; tool=$2; shift 2
  "$b" -b -t 6 --disable-autoexec "$scene" --python-exit-code 1 -P "$d/source/$tool.py" -- "$@"
}
(cd "$PARENT" && sha256sum -c --quiet SHA256SUMS)
mkdir "$OUTPUT"
d=$(cd "$OUTPUT" && pwd)
mkdir "$d/renders"
cp -r "$src" "$d/source"
cp "$PARENT/renders/Verge-Front.png" "$d/renders/"
M="$d/Magnolia-First-Wood.blend"
S="$PARENT/Magnolia-Silk.blend"
if [ -n "${REOPEN:-}" ]; then
  cp "$src"/../{Magnolia-First-Wood.blend,first-wood.json,terminal.json} "$d/"
else
  mkdir "$d/initial"
  run "$S" spindle "$d/initial"
  cp "$d/initial/first-wood.json" "$d"
  run "$d/initial/Magnolia-First-Wood.blend" tip "$d"
fi
run "$S" lineage "$d"
run "$M" control "$d"
run "$M" calendar "$d"
python3 "$d/source/compare.py" "$PARENT"
python3 "$d/source/scenes.py"
for part in shoot lateral release rest restore 'node tongue' third maturing bud flower adult phone1 phone2 phone3; do
  run "$M" take $part
done
python3 "$d/source/portable.py"
node "$d/source/profile.cjs"
python3 "$d/source/album.py"
python3 "$d/source/proof.py"
