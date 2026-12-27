#!/usr/bin/env bash
# Root-only short read-only numerical source export, no Blender save or render.
set -euo pipefail
umask 077
[[ $# == 3 && "$1" == ROOT_COORDINATED_SILK_ACTUAL_FRUIT_PAIR_NUMERIC_EXPORT_ONLY && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
permit="$1";master_sha="$2";stock_sha="$3"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/export_actual_silk_fruit_pair_actions_v1.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == c9226b92460f01af7eee2a4ee20445b7dd9ff23da7ba773b738d4b674e063ea0 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
master="$D/actual-rebuilt-supported-emergence-silk-v1/Persian-Silk-Rebuilt-Supported-Emergence-v1.blend"
stock="$D/actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$stock_sha" ]]
out="$D/actual-silk-native-fruit-pair-actions-v1";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 70s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$master" "$master_sha" "$stock_sha" "$out" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-silk-fruit-pair-source-actions.npz" && -f "$out/actual-silk-fruit-pair-source-actions-receipt.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$stock_sha" ]]
sha256sum "$out/actual-silk-fruit-pair-source-actions.npz" "$out/actual-silk-fruit-pair-source-actions-receipt.json"
