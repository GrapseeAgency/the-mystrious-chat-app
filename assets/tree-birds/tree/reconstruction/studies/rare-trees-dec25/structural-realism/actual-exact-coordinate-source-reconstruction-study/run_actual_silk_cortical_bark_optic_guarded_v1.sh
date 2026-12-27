#!/usr/bin/env bash
# Root alone. One fixed-camera source diagnostic; no master writes.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(baseline|candidate)$ && "$2" =~ ^(young|portrait|rootmacro)$ && "$3" == ROOT_COORDINATED_SILK_MATCHED_CORTICAL_BARK_OPTIC_ONLY && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";view="$2";permit="$3";master_sha="$4";stock_sha="$5"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/render_actual_silk_cortical_bark_optic_v1.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 41d0c674bc9351329c54f912c8de2d6f8453201e5d0b0825ecae1ccb4baf6087 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
if [[ "$mode" == baseline ]]; then
 master="$D/actual-rebuilt-supported-emergence-silk-v1/Persian-Silk-Rebuilt-Supported-Emergence-v1.blend"
 stock="$D/actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json"
else
 master="$D/actual-silk-cortical-bark-native-v1/Persian-Silk-Rebuilt-Cortical-Bark-v1.blend"
 stock="$D/actual-silk-cortical-bark-native-stock-v1/actual-silk-cortical-material-stock-receipt.json"
fi
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$stock_sha" ]]
out="$D/actual-silk-cortical-bark-optic-$mode-$view-v1";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$mode" "$view" "$master" "$master_sha" "$stock" "$stock_sha" "$out" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-native-optic.png" && -f "$out/actual-native-optic-receipt.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$stock_sha" ]]
sha256sum "$out/actual-native-optic.png" "$out/actual-native-optic-receipt.json"
