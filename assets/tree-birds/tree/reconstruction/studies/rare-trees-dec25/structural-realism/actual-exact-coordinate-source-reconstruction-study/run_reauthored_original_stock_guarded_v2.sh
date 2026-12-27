#!/usr/bin/env bash
# Root only one stock native reopen. New local reconstruction, no saves.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_DISTINCT_ORIGINAL_RECONSTRUCTION_STOCK_V2_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
sp="$1"; master_sha="$3"; meta_sha="$4"; raw_sha="$5"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$D/verify_reauthored_v1_native_editable_stock_v2.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == e9558fd280b881652ae615390dc893c4dc14875cf0a84c19f160959464060b4c ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/reconstruct_archived_prior_wood_key_coordinates_v1.py" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$D/verify_reauthored_v1_author_metadata_source_v1.py" | cut -d' ' -f1)" == 06a0aa5b613608287165783891b4ed9ac1aa87c8739c80fe0e11f32d8749c867 ]]
prior="$D/actual-original-source-reauthor-$sp-v1"
raw="$D/actual-stock-mathutils-recipe-coordinate-full-$sp-v1/reconstructed-original-coordinate-arrays.npz"
if [[ "$sp" == jac ]]; then master="$prior/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.blend";else master="$prior/Persian-Silk-Reconstructed-Original-Source-v1.blend";fi
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$prior/metadata-source-comparison.json" | cut -d' ' -f1)" == "$meta_sha" && "$(sha256sum "$raw" | cut -d' ' -f1)" == "$raw_sha" ]]
if [[ "$sp" == silk ]]; then
  fail="$D/actual-original-source-reauthor-silk-native-stock-v1-state"
  [[ "$(cat "$fail/exit-code.txt")" == 17 && "$(sha256sum "$fail/native.log" | cut -d' ' -f1)" == 7100ebcc0f860c461ecec2a1958ec2b4df76db85c7f47de25fb97961a6bb4fda ]]
fi
out="$D/actual-original-source-reauthor-$sp-native-stock-v2"
state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$sp" "$master" "$master_sha" "$meta_sha" "$raw" "$raw_sha" "$out" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/actual-native-reconstructed-original-stock-receipt.json" ]] && sha256sum "$out/actual-native-reconstructed-original-stock-receipt.json"
[[ "$rc" == 0 && -f "$out/actual-native-reconstructed-original-stock-receipt.json" ]]
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" ]]
echo "Actual original-reconstructed native stock scope passed, held any mature integrated art."
