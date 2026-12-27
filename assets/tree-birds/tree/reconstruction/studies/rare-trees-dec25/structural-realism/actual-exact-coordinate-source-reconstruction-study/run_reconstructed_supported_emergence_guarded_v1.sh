#!/usr/bin/env bash
# Root only; one species, one bound author or independent no-save stock.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(author|stock)$ && "$2" =~ ^(jac|silk)$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";sp="$2";permit="$3";master_sha="$4";receipt_sha="$5"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
A="$D/author_reconstructed_supported_emergence_v1.py"
S="$D/verify_reconstructed_supported_emergence_stock_v1.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$A" | cut -d' ' -f1)" == 9f24d4d7b331b221c7ef063df553fedfb88ede6751e4e6c5de8cf6e52bb0286e ]]
[[ "$(sha256sum "$S" | cut -d' ' -f1)" == b6fe6ecf6ecef6aef1e27c22d70f78b6ca47b0a561916c096fbd216de6b1a8c6 ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/reconstruct_archived_prior_wood_key_coordinates_v1.py" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$D/verify_reauthored_v1_native_editable_stock_v1.py" | cut -d' ' -f1)" == f81d343b2c0eb6c885e8f87617f7861d358b7423111e88be8839b0b342dc5e20 ]]
[[ "$(sha256sum "$D/verify_recovered_root_upper_continuous_world_merge_v1.py" | cut -d' ' -f1)" == d869eb9beb4044fc7486c439700a582b2257f7e1d8cfce081a47983791975508 ]]
if [[ "$sp" == jac ]]; then
  priorname="Cerrado-Jacaranda-Rebuilt-Structural-v3.blend"; name="Cerrado-Jacaranda-Rebuilt-Supported-Emergence-v1.blend"
  owner="$B/structural-realism/jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz"; op=92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b
else
  priorname="Persian-Silk-Rebuilt-Structural-v4.blend"; name="Persian-Silk-Rebuilt-Supported-Emergence-v1.blend"
  owner="$B/structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz"; op=8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486
fi
[[ "$(sha256sum "$owner" | cut -d' ' -f1)" == "$op" ]]
candidate="$D/actual-rebuilt-supported-emergence-$sp-v1"
if [[ "$mode" == author ]]; then
  [[ "$permit" == ROOT_COORDINATED_EXACT_RECONSTRUCTED_SUPPORTED_EMERGENCE_ONLY ]]
  master="$D/actual-rebuilt-structural-cambium-$sp-v1/$priorname"
  receipt="$D/actual-rebuilt-structural-cambium-$sp-stock-v1/actual-rebuilt-structural-native-stock-receipt.json"
  out="$candidate";script="$A"
  args=("$sp" "$master" "$master_sha" "$receipt_sha" "$out/$name" "$permit")
else
  [[ "$permit" == ROOT_COORDINATED_EXACT_RECONSTRUCTED_SUPPORTED_EMERGENCE_STOCK_ONLY ]]
  master="$candidate/$name";receipt="$candidate/actual-distinct-supported-emergence-author-receipt.json"
  out="$D/actual-rebuilt-supported-emergence-$sp-stock-v1";script="$S"
  args=("$sp" "$master" "$master_sha" "$receipt_sha" "$out")
fi
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$receipt" | cut -d' ' -f1)" == "$receipt_sha" ]]
state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$script" -- "${args[@]}" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ "$rc" == 0 && "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" ]]
if [[ "$mode" == author ]]; then
  [[ -f "$out/$name" && -f "$out/${name%.blend}.author.json" && -f "$out/actual-distinct-supported-emergence-author-receipt.json" ]]
  sha256sum "$out/$name" "$out/${name%.blend}.author.json" "$out/actual-distinct-supported-emergence-author-receipt.json"
else
  [[ -f "$out/actual-rebuilt-supported-emergence-stock-receipt.json" ]]
  sha256sum "$out/actual-rebuilt-supported-emergence-stock-receipt.json"
fi
