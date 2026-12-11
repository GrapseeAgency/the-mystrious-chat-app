#!/usr/bin/env bash
set -euo pipefail
if [[ $# -lt 1 || $# -gt 2 ]]; then
  printf 'Usage: %s NEW_OUTPUT_DIRECTORY [1080|1440|1800]\n' "$0" >&2
  exit 2
fi
day="${2:-1800}"
case "$day" in 1080|1440|1800) ;; *) exit 2 ;; esac
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
tree="$(cd -- "$here/.." && pwd -P)"
mkdir -- "$1"
dest="$(cd -- "$1" && pwd -P)"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
blender="${BLENDER_BIN:-blender}"
python="${PYTHON_BIN:-python3}"
cp -- "$here/source/author_continuation.py" "$here/inputs/framework-birth-days.json" "$work/"
for d in 720 1080 1440 1800; do
  cat -- "$here"/inputs/base-"$d".jsonl.gz.part* | gzip -dc
done > "$work/base-poses.jsonl"
"$python" "$here/source/verify_dated.py" "$work" "$here/evidence/dated-pose-checksums.json" input
"$python" "$work/author_continuation.py"
"$python" "$here/source/verify_dated.py" "$work" "$here/evidence/dated-pose-checksums.json" output
"$blender" -b --disable-autoexec "$tree/Original-Garden-Stage.blend" --python-exit-code 2 \
  --python "$here/source/author_snapshot.py" -- "$work/pose-$day.json" "$tree/source" "$dest/base.blend"
if [[ "$day" == 1080 ]]; then
  "$blender" -b --disable-autoexec "$dest/base.blend" --python-exit-code 2 \
    --python "$here/source/apply_policy.py" -- "$here/source" "$dest/editable-$day.blend"
else
  "$blender" -b --disable-autoexec "$dest/base.blend" --python-exit-code 2 \
    --python "$here/source/fit.py" -- "$dest/editable-$day.blend"
fi
"$blender" -b --disable-autoexec "$dest/editable-$day.blend" --python-exit-code 2 \
  --python "$here/source/check_snapshot_lamina.py" -- "$dest/contact-$day.json"
"$python" - "$dest/contact-$day.json" "$here/evidence/contact-$day.json" <<'PY'
import json,sys
a,b=(json.load(open(p)) for p in sys.argv[1:])
for field in ("day","positive_leaf_blades","all_blade_pairs","detected_lamina_crossings"):
    assert a[field]==b[field], (field,a[field],b[field])
PY
