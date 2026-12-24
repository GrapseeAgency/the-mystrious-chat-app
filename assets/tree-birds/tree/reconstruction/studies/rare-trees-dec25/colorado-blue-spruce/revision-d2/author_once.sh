#!/usr/bin/env bash
# Set RARE_NATIVE_SLOT to the coordinating root's approved slot token before invocation.
set -euo pipefail
cd "$(dirname "$0")"
species="${1:?spruce or eucalyptus}"; B="${2:-/usr/bin/blender}"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'A root-approved author-only serial window is required.' >&2; exit 29; }
case "$species" in spruce) file=Colorado-Blue-Spruce-initial.blend;; eucalyptus) file=Rainbow-Eucalyptus-initial.blend;; *) exit 30;; esac
[ ! -e "$file" ] && [ ! -e checks/initial-native-reopen.json ] && [ ! -e checks/initial-native-author.log ] && [ ! -e checks/initial-native-reopen.log ]
test "$(df -B1 --output=avail . | tail -1)" -gt 2000000000
flock -w 135 /tmp/anuxeve-native.lock sh -c 'awk "/MemAvailable:/{exit !(\$2>=4900000)}" /proc/meminfo && exec "$@"' source-only timeout --preserve-status 120 "$B" -b -t 2 --disable-autoexec --python-exit-code 4 -P Source/build_tree.py -- "$species" "$file" >checks/initial-native-author.log 2>&1
[ -s "$file" ]
flock -w 135 /tmp/anuxeve-native.lock sh -c 'awk "/MemAvailable:/{exit !(\$2>=4900000)}" /proc/meminfo && exec "$@"' source-only timeout --preserve-status 75 "$B" -b -t 2 --disable-autoexec "$file" --python-exit-code 4 -P Source/reopen_native.py -- "$species" checks/wood-genome-final.json checks/initial-native-reopen.json >checks/initial-native-reopen.log 2>&1
sha256sum "$file" checks/initial-native-reopen.json
