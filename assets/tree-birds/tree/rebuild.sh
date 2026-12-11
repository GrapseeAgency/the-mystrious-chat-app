#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 1 ]]; then printf 'Usage: %s NEW_OUTPUT_DIRECTORY\n' "$0" >&2; exit 2; fi
script_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
mkdir -- "$1"
dest="$(cd -- "$1" && pwd -P)"
temp="$(mktemp -d)"
trap 'rm -rf -- "$temp"' EXIT
cp -R -- "$script_root/source/." "$temp/"
blender_bin="${BLENDER_BIN:-blender}"
node "$temp/native-input.mjs"
"$blender_bin" -b --disable-autoexec "$script_root/Original-Garden-Stage.blend" --python-exit-code 2 \
  --python "$temp/author.py" -- "$temp"
"$blender_bin" -b --disable-autoexec "$temp/Anuxeve-Living-Branch-System.blend" --python-exit-code 2 \
  --python "$temp/apply-facing.py" -- "$dest" "$temp/fit-master.json"
mv -- "$dest/Anuxeve-Living-Branch-System.blend" "$dest/Anuxeve-Tree-Editable-Original.blend"
"$blender_bin" -b --disable-autoexec "$dest/Anuxeve-Tree-Editable-Original.blend" --python-exit-code 2 \
  --python "$temp/author_bark_maturation.py" -- "$dest/Anuxeve-Tree-Editable-Bark.blend"
"$blender_bin" -b --disable-autoexec --python-exit-code 2 --python "$temp/check_bark_edit.py" -- \
  "$dest/Anuxeve-Tree-Editable-Original.blend" "$dest/Anuxeve-Tree-Editable-Bark.blend" "$dest/bark-geometry-parity.json"
