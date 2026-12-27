#!/usr/bin/env bash
# Root-only actual V2/V3.1 source reconstruction from verified new original scene.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_CONTENT_BOUND_LIVING_CROWN_RECONSTRUCTION_V2_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
sp="$1"; master_sha="$3"; stock_sha="$4"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$D/reauthor_living_crown_from_verified_reconstructed_v1_v2.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == 156c90335145ad337a53959877987d80c8ad502e889cb57c7a1fcb491c600d5c ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/reconstruct_archived_prior_wood_key_coordinates_v1.py" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
prior="$D/actual-original-source-reauthor-$sp-v1"
rec="$D/actual-original-source-reauthor-$sp-native-stock-v2/actual-native-reconstructed-original-stock-receipt.json"
raw="$D/actual-stock-mathutils-recipe-coordinate-full-$sp-v1/reconstructed-original-coordinate-arrays.npz"
raw_sha="$(sha256sum "$raw" | cut -d' ' -f1)"
if [[ "$sp" == jac ]]; then
 master="$prior/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.blend"
 name="Cerrado-Jacaranda-Rebuilt-Living-Crown-v2.blend"
else
 master="$prior/Persian-Silk-Reconstructed-Original-Source-v1.blend"
 name="Persian-Silk-Rebuilt-Living-Crown-v31.blend"
fi
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$rec" | cut -d' ' -f1)" == "$stock_sha" ]]
python3 -B - "$rec" "$raw_sha" "$sp" <<'PY'
import json,sys
o=json.load(open(sys.argv[1]))
assert o['species']==sys.argv[3] and o['complete_native_original_stock_scope_pass'] and o['all_original_wood_key_coordinate_matches'] and o['all_exact_radial_replay_prior_coordinate_matches']
assert o['exact_recovered_source_prior_raw_archive_sha256']==sys.argv[2] and o['old_original_binary_scene_identity_not_claimed']
PY
out="$D/actual-rebuilt-living-crown-$sp-v1"
state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$sp" "$master" "$master_sha" "$stock_sha" "$raw" "$raw_sha" "$out/$name" ROOT_COORDINATED_CONTENT_BOUND_LIVING_CROWN_RECONSTRUCTION_V2_ONLY >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/$name" && -f "$out/living-crown-reconstruction-source-receipt.json" ]]
sha256sum "$out/$name" "$out/${name%.blend}.author.json" "$out/living-crown-reconstruction-source-receipt.json"
