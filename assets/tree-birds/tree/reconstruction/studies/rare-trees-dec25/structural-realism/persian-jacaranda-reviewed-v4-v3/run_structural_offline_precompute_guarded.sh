#!/bin/bash
# Exactly one separately assigned pure offline precompute. No native Blender.
set -euo pipefail
umask 077
test "$#" -eq 1
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
script="$work/precompute_structural_native_keys.py"
kernel="$work/living_structural_axes.py"
author="$work/author_structural_continuity.py"
guard="$work/no_network_pure_precompute_exec.py"
helper="$base/neutral_factory_ui.py"
case "$1" in
 persian-silk-tree)
  master="$base/persian-silk-tree/v3-1-clean-native-source/persian-silk-tree-native-v3-1-living-crown.blend"
  mh=846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3
  ah=cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583
  out="$work/persian-v4-offline-precompute-attempt1";;
 cerrado-jacaranda-study)
  master="$base/cerrado-jacaranda-study/v2-clean-native-source/cerrado-jacaranda-native-v2-dry-living-crown.blend"
  mh=99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7
  ah=539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3
  out="$work/jacaranda-v3-offline-precompute-attempt1";;
 *) exit 2;;
esac
log="$out.supervised.log"
for p in "$python" "$script" "$kernel" "$author" "$guard" "$helper" "$master" "${master%.blend}.author.json"; do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796 "$python" 965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a "$script" 3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4 "$kernel" 7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b "$author" f43e7795121fb370297d8fb4615932b8d647ef6b12694bb83c91f9e01a7ad2cd "$guard" 61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d "$helper" "$mh" "$master" "$ah" "${master%.blend}.author.json" | sha256sum --strict -c -
test -w "$work";test ! -e "$out";test ! -e "$log"
lock=/tmp/anuxeve-native.lock
test -f "$lock" && test ! -L "$lock"
(
 # Deliberately use the existing shared serial lane, once, even though this
 # is pure CPU work, so no concurrent high-RAM native render can be displaced.
 flock -n 9 || { echo 'Shared native lane busy; no pure computation launched.' >&2; exit 75; }
 test ! -e "$out" && test ! -e "$log"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 (
  date -u '+Pure offline precompute acquired %FT%TZ'
  TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
  time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n 8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$script" "$1" "$master" "$helper" "$out"
  date -u '+Pure offline precompute released %FT%TZ'
 ) >"$log" 2>&1
) 9<>"$lock"
test -s "$out/structural-precompute-receipt.json" && test -s "$out/corrected-native-ring-arrays.npz"
printf '%s  %s\n' "$mh" "$master" "$ah" "${master%.blend}.author.json" | sha256sum --strict -c -
sha256sum "$out/structural-precompute-receipt.json" "$out/corrected-native-ring-arrays.npz"
