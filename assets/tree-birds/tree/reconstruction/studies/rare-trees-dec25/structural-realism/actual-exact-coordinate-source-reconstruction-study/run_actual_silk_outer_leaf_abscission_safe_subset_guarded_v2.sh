#!/usr/bin/env bash
# Root-only actual shared donor native author/stock, preserve old masters.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_ACTUAL_LEAF_ABSCISSION_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4"
[[ "$permit" == ROOT_COORDINATED_SILK_ACTUAL_LEAF_ABSCISSION_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_outer_leaf_abscission_safe_subset_v2.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 0b69871a3d0d7be196adebef5eba7755cbaf198fa5fb5f494eac0f947c27bbef ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
if [[ "$mode" == author ]];then
 m="$D/actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend"
 r="$D/actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json"
 o="$D/actual-silk-leaf-abscission-safe-native-v2"
 result="$o/Persian-Silk-Four-Leaf-Abscission-Diagnostic-v2.blend";wall=250
else
 m="$D/actual-silk-leaf-abscission-safe-native-v2/Persian-Silk-Four-Leaf-Abscission-Diagnostic-v2.blend"
 r="$D/actual-silk-leaf-abscission-safe-native-v2/actual-native-leaf-abscission-author-receipt.json"
 o="$D/actual-silk-leaf-abscission-safe-native-stock-v2"
 result="$o/actual-native-leaf-abscission-stock-receipt.json";wall=230
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s "${wall}s" python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$m" "$ms" "$rs" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]]; then
 [[ "$(find "$o" -type f|wc -l)" == 3 ]]
else
 [[ "$(find "$o" -type f|wc -l)" == 1 ]]
fi
sha256sum "$o"/*
