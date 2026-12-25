#!/bin/bash
# Future actual V4 independent guarded stock readback only, not author or render.
# Usage: bash reopen_persian_v4_guarded_phase.sh keys|age|season MASTER_SHA AUTHOR_SHA IDENTITY_SHA
# Root must independently review and supply actual exact clean-source hashes after native author.
set -euo pipefail
umask 077
test "$#" -eq 4
phase="$1";master_sha="$2";author_sha="$3";proof_sha="$4"
case "$phase" in keys|age|season) ;; *) exit 64;; esac
for h in "$master_sha" "$author_sha" "$proof_sha";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v4-structural-clean-native-source"
master="$clean/persian-silk-tree-native-v4-living-junctions.blend"
author="${master%.blend}.author.json"
proof="$clean/neutral-factory-ui-identity-proof.json"
prior="$base/persian-silk-tree/v3-1-clean-native-source/persian-silk-tree-native-v3-1-living-crown.author.json"
pre="$work/persian-v4-offline-precompute-attempt1"
receipt="$pre/structural-precompute-receipt.json"
arrays="$pre/corrected-native-ring-arrays.npz"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/independent-stock-v4-$phase-attempt1"
verify() {
 for p in "$master" "$author" "$proof" "$prior" "$receipt" "$arrays" "$guard" "$binary" \
 "$work/verify_persian_v4_independent_stock.py" "$work/living_structural_axes.py";do
  test -f "$p";test ! -L "$p"
 done
 printf '%s  %s\n' \
 "$master_sha" "$master" "$author_sha" "$author" "$proof_sha" "$proof" \
 'cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583' "$prior" \
 '820a36b788efb42574314b1ffb2bdcd46238b3643cdbbfa0e1be98dd165842b4' "$receipt" \
 '2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a' "$arrays" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" \
 '54936f667af4534090d1df8e11b3a9c4e9d87e3a90db90aca984ad711a15d384' "$work/verify_persian_v4_independent_stock.py" \
 '3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4' "$work/living_structural_axes.py" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Persian V4: shared native lane busy before any output';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 verify
 mkdir -m 700 "$out"
 mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$work/verify_persian_v4_independent_stock.py" "$work/living_structural_axes.py" "$out/source/"
 printf '%s  %s\n' \
 '54936f667af4534090d1df8e11b3a9c4e9d87e3a90db90aca984ad711a15d384' "$out/source/verify_persian_v4_independent_stock.py" \
 '3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4' "$out/source/living_structural_axes.py" | sha256sum --strict -c -
 trap 'date -u "+Persian V4 reopen slot released %FT%TZ"' EXIT
 date -u '+Persian V4 independent stock reopen acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i \
 PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" \
 BLENDER_USER_CONFIG="$out/config" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 \
 --python-exit-code 17 --python "$out/source/verify_persian_v4_independent_stock.py" -- "$phase" "$out/native-v4-$phase-reopen.json" \
 "$master_sha" "$author_sha" "$proof_sha" "$receipt" "$prior"
 } >"$out/reopen.log" 2>&1
 test -s "$out/native-v4-$phase-reopen.json"
 verify
 sha256sum "$master" "$author" "$out/native-v4-$phase-reopen.json" > "$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
