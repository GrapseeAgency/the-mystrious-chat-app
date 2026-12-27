#!/usr/bin/env bash
# Root only, distinct independent actual stock after hidden matrix diagnostic.
set -euo pipefail
umask 077
[[ $# == 3 && "$1" == ROOT_COORDINATED_EXACT_SILK_SUPPORTED_EMERGENCE_EVALUATED_STOCK_V3_ONLY && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
permit="$1";master_sha="$2";receipt_sha="$3"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/verify_reconstructed_supported_emergence_stock_v3.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 874ae1e846921c6c31b431a665c2ee2d3e2d45a65ec7a40330b193d8872c7ba6 ]]
[[ "$(sha256sum "$D/diagnose_actual_silk_support_hidden_owner_world_v3.py"|cut -d' ' -f1)" == 3d3a45f15c40cff299d391842d043ad68265faacf12b7cc8850fee8952c0ec31 ]]
[[ "$(sha256sum "$D/actual-silk-supported-hidden-owner-matrix-diagnostic-v3/actual-native-hidden-owner-matrix-diagnostic.json"|cut -d' ' -f1)" == 5402c16d31b2297b264e67cd4529af62e12275b8e684b68a610d3b6733050ec7 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
master="$D/actual-rebuilt-supported-emergence-silk-v1/Persian-Silk-Rebuilt-Supported-Emergence-v1.blend"
receipt="$D/actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$receipt"|cut -d' ' -f1)" == "$receipt_sha" ]]
out="$D/actual-rebuilt-supported-emergence-silk-stock-v3";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 220s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- silk "$master" "$master_sha" "$receipt_sha" "$out" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-rebuilt-supported-emergence-stock-receipt.json" && -f "$out/actual-repeated-native-hidden-matrix-assay-v3.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$receipt"|cut -d' ' -f1)" == "$receipt_sha" ]]
sha256sum "$out/actual-rebuilt-supported-emergence-stock-receipt.json" "$out/actual-repeated-native-hidden-matrix-assay-v3.json"
