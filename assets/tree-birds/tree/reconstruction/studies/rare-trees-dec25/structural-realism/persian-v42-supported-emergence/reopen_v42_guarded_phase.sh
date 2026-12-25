#!/bin/bash
# One future exact clean V4.2 independent stock readback phase, no render/save.
# Actual NEW source hashes only after native audited author and clean readback.
set -euo pipefail
umask 077
test "$#" -eq 4
phase="$1";mh="$2";ah="$3";ih="$4"
rh=e6a4b0db2021fee9e9291816ffcadd5b3eeeb01eabaa6ef6eb9f77511e3648a2
nh=8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486
case "$phase" in keys|young|emergence|season) ;; *) exit 64;;esac
for h in "$mh" "$ah" "$ih" "$rh" "$nh";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v42-supported-emergence-clean-native-source"
v41="$base/structural-realism/persian-v41-supported-emergence"
master="$clean/persian-silk-tree-native-v42-supported-emergence.blend";author="${master%.blend}.author.json";proof="$clean/neutral-factory-ui-identity-proof.json"
recipe="$v41/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json"
curves="$v41/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz"
arrays="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
prior="$base/persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json"
audit="$work/verify_v42_independent_stock.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/independent-stock-v42-$phase-attempt1"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$proof" "$recipe" "$curves" "$arrays" "$prior" "$audit" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' "$mh" "$master" "$ah" "$author" "$ih" "$proof" "$rh" "$recipe" "$nh" "$curves" \
 '2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a' "$arrays" \
 '0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe' "$prior" \
 'd58e8837e5ef62de1c73180dd58ae2c34d40d91680dc55677b29a2aef92c8e20' "$audit" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no V4.2 readback launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Persian V4.2 independent reopen lane released %FT%TZ"' EXIT
 date -u '+Persian V4.2 independent reopen lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$audit" -- "$phase" "$out/native-v42-$phase-reopen.json" "$mh" "$ah" "$ih" "$recipe" "$rh" "$nh" "$arrays" "$prior"
 } >"$out/reopen.log" 2>&1
 test -s "$out/native-v42-$phase-reopen.json"
 verify
 sha256sum "$master" "$author" "$out/native-v42-$phase-reopen.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
