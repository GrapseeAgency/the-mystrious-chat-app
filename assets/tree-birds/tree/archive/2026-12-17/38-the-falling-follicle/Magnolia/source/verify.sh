#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 3 ]]; then
  echo 'Usage: verify.sh /path/to/Blender /path/to/sealed-parent.blend /empty/audit-directory' >&2
  exit 2
fi
cd "$(dirname "$0")/.."
root="$(pwd)"
sha256sum --quiet -c SHA256SUMS
b="$1";p="$2";o="$3"
for form in 04 01; do
 "$b" -b "$p" --disable-autoexec -t 4 --python-exit-code 4 --python "$root/source/check.py" -- "$o" "$root/Magnolia-The-Falling-Follicle.blend" "$form"
done
