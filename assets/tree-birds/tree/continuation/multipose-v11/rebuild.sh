#!/usr/bin/env bash
set -euo pipefail
[[ $# -ge 1 && $# -le 2 ]] || { echo 'Usage: rebuild.sh NEW_OUTPUT_DIRECTORY [all|1079|1079.25|1079.5|1079.75|1080|1080.25|1080.5|1080.75|1081]' >&2; exit 2; }
selected="${2:-all}"
case "$selected" in all|1079|1079.25|1079.5|1079.75|1080|1080.25|1080.5|1080.75|1081) ;; *) exit 2 ;; esac
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
continuation="$(cd -- "$here/.." && pwd -P)"
tree="$(cd -- "$continuation/.." && pwd -P)"
mkdir -- "$1"
dest="$(cd -- "$1" && pwd -P)"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
blender="${BLENDER_BIN:-blender}"
python="${PYTHON_BIN:-python3}"
cp -- "$continuation/source/author_continuation.py" "$continuation/inputs/framework-birth-days.json" "$work/"
for d in 720 1080 1440 1800; do cat -- "$continuation"/inputs/base-"$d".jsonl.gz.part* | gzip -dc; done > "$work/base-poses.jsonl"
"$python" "$continuation/source/verify_dated.py" "$work" "$continuation/evidence/dated-pose-checksums.json" input
"$python" "$work/author_continuation.py"
"$python" "$continuation/source/verify_dated.py" "$work" "$continuation/evidence/dated-pose-checksums.json" output
if [[ "$selected" == all ]]; then days=(1079 1079.25 1079.5 1079.75 1080 1080.25 1080.5 1080.75 1081); else days=("$selected"); fi
for day in "${days[@]}"; do
  target="$dest/day-$day"; mkdir -- "$target"
  "$python" "$here/replay_delta.py" "$work/pose-1080.json" "$target/pose.json" "$day"
  "$blender" -b --disable-autoexec "$tree/Original-Garden-Stage.blend" --python-exit-code 2 --python "$continuation/source/author_snapshot.py" -- "$target/pose.json" "$tree/source" "$target/raw.blend"
  "$blender" -b --disable-autoexec "$target/raw.blend" --python-exit-code 2 --python "$continuation/source/apply_policy.py" -- "$continuation/source" "$target/baseline.blend"
  "$blender" -b --disable-autoexec "$target/baseline.blend" --python-exit-code 2 --python "$here/apply_shared.py" -- "$here" "$target/shared.blend"
  "$blender" -b --disable-autoexec "$target/shared.blend" --python-exit-code 2 --python "$continuation/source/check_snapshot_lamina.py" -- "$target/contact-shared.json"
  "$blender" -b --disable-autoexec "$target/shared.blend" --python-exit-code 2 --python "$here/audit_shared_preservation.py" -- "$here" "$target/baseline.blend" "$target/shared.blend"
  "$python" - "$target/contact-shared.json" "$here/evidence/contact-$day.json" <<'PY'
import json,sys
actual,expected=[json.load(open(p)) for p in sys.argv[1:]]
for k in ['day','positive_leaf_blades','all_blade_pairs','detected_lamina_crossings']:assert actual[k]==expected[k],(k,actual[k],expected[k])
PY
 done
printf '%s\n' 'Sampled non-coplanar detector replay matched. No continuous, coplanar-contact, wind, seasonal or Profile clearance certificate.'
