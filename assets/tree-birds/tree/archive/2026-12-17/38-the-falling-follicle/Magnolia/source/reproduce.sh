#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 3 ]]; then
  echo 'Usage: reproduce.sh /path/to/Blender /path/to/sealed-parent.blend /new/working-directory' >&2
  exit 2
fi
src="$(cd "$(dirname "$0")" && pwd)"
"$1" -b "$2" --disable-autoexec -t 4 --python-exit-code 4 --python "$src/author.py" -- "$3"
