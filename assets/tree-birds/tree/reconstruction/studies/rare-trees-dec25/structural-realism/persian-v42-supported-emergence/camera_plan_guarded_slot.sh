#!/bin/bash
# One separately approved V4.2 actual camera-only geometry-plan slot.
# No native render, no scene save, no source edit. Reopen proof required first.
set -euo pipefail
umask 077
test "$#" -ge 4
shot="$1";shift
case "$shot" in
 birth-collar|birth-established-parent|birth-late-twig) test "$#" -eq 3;;
 root-overview|root-bark|major-union) test "$#" -eq 4;;
 *) exit 64;;
esac
kh="$1";yh="$2";eh="$3";sh="${4:-}"
for h in "$@";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v42-supported-emergence-clean-native-source"
master="$clean/persian-silk-tree-native-v42-supported-emergence.blend"
author="${master%.blend}.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v42-keys-attempt1/native-v42-keys-reopen.json"
young="$clean/independent-stock-v42-young-attempt1/native-v42-young-reopen.json"
emergence="$clean/independent-stock-v42-emergence-attempt1/native-v42-emergence-reopen.json"
season="$clean/independent-stock-v42-season-attempt1/native-v42-season-reopen.json"
source="$work/actual_v42_supported_close_camera.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
out="$clean/camera-plan-$shot-attempt1"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$source" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57' "$master" \
 '191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8' "$author" \
 '41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4' "$identity" \
 "$kh" "$keys" "$yh" "$young" "$eh" "$emergence" \
 '7dcb70cca5959d3aa9f4f698ade05819ecd8c2194a676000c455e273cc201286' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 if [ "$#" -eq 4 ];then test -f "$season";test ! -L "$season";printf '%s  %s\n' "$sh" "$season"|sha256sum --strict -c -;fi
}
(
 flock -n 9 || { echo 'Shared native lane busy; no V4.2 camera plan launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
 verify "$@"
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+V4.2 actual camera-plan lane released %FT%TZ"' EXIT
 date -u '+V4.2 actual camera-plan lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$shot" "$out/actual-camera-plan.json" "$@"
 } >"$out/camera-plan.log" 2>&1
 test -s "$out/actual-camera-plan.json"
 verify "$@"
 sha256sum "$out/actual-camera-plan.json"
) 9<>"$lock"
