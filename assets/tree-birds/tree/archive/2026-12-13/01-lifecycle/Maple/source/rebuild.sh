#!/usr/bin/env bash
# Usage: bash source/rebuild.sh /absolute/path/to/a/new/output-directory
# This reconstructs the archived source in an isolated working directory.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
tree="$here/origin"
c="$tree/continuation"
mkdir -- "$1"
out="$(cd "$1" && pwd -P)"
mkdir "$out/work" "$out/checks"
w="$out/work"
B="${BLENDER_BIN:-blender}"
P="${PYTHON_BIN:-/usr/bin/python3}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cp "$c/source/author_continuation.py" "$c/inputs/framework-birth-days.json" "$w/"
for d in 720 1080 1440 1800; do
  cat "$c"/inputs/base-"$d".jsonl.gz.part* | gzip -dc
done > "$w/base-poses.jsonl"
"$P" "$c/source/verify_dated.py" "$w" "$c/evidence/dated-pose-checksums.json" input
"$P" "$w/author_continuation.py"
"$P" "$c/source/verify_dated.py" "$w" "$c/evidence/dated-pose-checksums.json" output
run(){ "$B" -b -t 2 --disable-autoexec "$1" --python-exit-code 2 -P "$2" -- "${@:3}"; }
run "$tree/Original-Garden-Stage.blend" "$c/source/author_snapshot.py" "$w/pose-1800.json" "$tree/source" "$w/base.blend"
run "$w/base.blend" "$c/source/fit.py" "$w/editable-1800.blend"
run "$w/editable-1800.blend" "$c/source/check_snapshot_lamina.py" "$out/checks/source-contact-1800.json"
run "$w/editable-1800.blend" "$here/growth.py" "$w/pose-1800.json" "$w/extension.blend"
run "$w/extension.blend" "$here/clearance.py" "$out/Maple.blend"
run "$out/Maple.blend" "$here/audit.py" "$out/checks/evaluated.json"
run "$out/Maple.blend" "$here/check_lamina.py" "$out/checks" 1 203 390 577 752 803 941
