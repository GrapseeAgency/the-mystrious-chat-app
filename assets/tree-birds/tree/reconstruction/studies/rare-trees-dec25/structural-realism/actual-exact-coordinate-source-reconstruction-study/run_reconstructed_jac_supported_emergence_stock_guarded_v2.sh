#!/usr/bin/env bash
# Root only, distinct independent actual stock after hidden matrix diagnostic.
set -euo pipefail
umask 077
[[ $# == 3 && "$1" == ROOT_COORDINATED_EXACT_JAC_SUPPORTED_EMERGENCE_EVALUATED_STOCK_V2_ONLY && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
permit="$1";master_sha="$2";receipt_sha="$3"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/verify_reconstructed_jac_supported_emergence_stock_v2.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == edaa8ceeeec6853e1940db7c56ebfd8131976d6466220d9ef417a33175a0f485 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
master="$D/actual-rebuilt-supported-emergence-jac-v1/Cerrado-Jacaranda-Rebuilt-Supported-Emergence-v1.blend"
receipt="$D/actual-rebuilt-supported-emergence-jac-v1/actual-distinct-supported-emergence-author-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$receipt"|cut -d' ' -f1)" == "$receipt_sha" ]]
out="$D/actual-rebuilt-supported-emergence-jac-stock-v2";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 275s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- jac "$master" "$master_sha" "$receipt_sha" "$out" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-rebuilt-supported-emergence-stock-receipt.json" && -f "$out/actual-jac-supported-native-matrix-witness-v2.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$receipt"|cut -d' ' -f1)" == "$receipt_sha" ]]
sha256sum "$out/actual-rebuilt-supported-emergence-stock-receipt.json" "$out/actual-jac-supported-native-matrix-witness-v2.json"
