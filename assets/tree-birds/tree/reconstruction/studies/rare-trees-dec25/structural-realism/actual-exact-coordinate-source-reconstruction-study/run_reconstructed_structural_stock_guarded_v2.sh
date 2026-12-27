#!/usr/bin/env bash
# Root-only independent native structural source reconstruction readback.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_REBUILT_STRUCTURAL_NATIVE_STOCK_WITH_FRUIT_BINDING_V2_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
sp="$1"; master_sha="$3"; prov_sha="$4"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$D/verify_rebuilt_structural_native_stock_v2.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == c5a706e02c429a34752a6f97747eba7efbd5a2092b414d81e6400ab2bdfbcbdc ]]
[[ "$(sha256sum "$D/verify_actual_reconstructed_living_fruit_binding_v1.py" | cut -d' ' -f1)" == 09c0de0c0c065278a91495da783deb4cc95298a6aa48624620608e48eef0a2a0 ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/reconstruct_archived_prior_wood_key_coordinates_v1.py" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$D/verify_reauthored_v1_native_editable_stock_v1.py" | cut -d' ' -f1)" == f81d343b2c0eb6c885e8f87617f7861d358b7423111e88be8839b0b342dc5e20 ]]
[[ "$(sha256sum "$D/reauthor_structural_cambium_from_verified_rebuilt_living_crown_v1.py" | cut -d' ' -f1)" == 5cb643f174c7b7fb6773c90ba0cb3cd3b8c7c3bc3977cd8a057d7abaef5c3e5a ]]
prior="$D/actual-rebuilt-structural-cambium-$sp-v1"
if [[ "$sp" == jac ]]; then master="$prior/Cerrado-Jacaranda-Rebuilt-Structural-v3.blend";else master="$prior/Persian-Silk-Rebuilt-Structural-v4.blend";fi
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$prior/actual-distinct-structural-native-reconstruction-receipt.json" | cut -d' ' -f1)" == "$prov_sha" ]]
out="$D/actual-rebuilt-structural-cambium-$sp-stock-v1";state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$sp" "$master" "$master_sha" "$prov_sha" "$out" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/actual-rebuilt-structural-native-stock-receipt.json" ]] && sha256sum "$out/actual-rebuilt-structural-native-stock-receipt.json"
[[ "$rc" == 0 && -f "$out/actual-rebuilt-structural-native-stock-receipt.json" ]]
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" ]]
