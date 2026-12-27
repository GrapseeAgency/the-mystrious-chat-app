#!/usr/bin/env bash
# Root only; exact reauthored V2/V3.1 actual native source and full original
# corrected numeric archive both required. Never use unknown input master.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_CONTENT_BOUND_STRUCTURAL_RECONSTRUCTION_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
sp="$1"; master_sha="$3"; stock_sha="$4"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$D/reauthor_structural_cambium_from_verified_rebuilt_living_crown_v1.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == 5cb643f174c7b7fb6773c90ba0cb3cd3b8c7c3bc3977cd8a057d7abaef5c3e5a ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/reconstruct_archived_prior_wood_key_coordinates_v1.py" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$B/structural-realism/persian-jacaranda-reviewed-v4-v3/author_structural_continuity.py" | cut -d' ' -f1)" == 7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b ]]
prior="$D/actual-rebuilt-living-crown-$sp-v1";stock="$D/actual-rebuilt-living-crown-$sp-stock-v1/actual-rebuilt-living-crown-native-stock-receipt.json"
if [[ "$sp" == jac ]]; then 
 master="$prior/Cerrado-Jacaranda-Rebuilt-Living-Crown-v2.blend"; name="Cerrado-Jacaranda-Rebuilt-Structural-v3.blend"
 archive="$B/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
 hash=1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849
else
 master="$prior/Persian-Silk-Rebuilt-Living-Crown-v31.blend"; name="Persian-Silk-Rebuilt-Structural-v4.blend"
 archive="$B/structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
 hash=2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a
fi
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock" | cut -d' ' -f1)" == "$stock_sha" && "$(sha256sum "$archive" | cut -d' ' -f1)" == "$hash" ]]
out="$D/actual-rebuilt-structural-cambium-$sp-v1";state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$sp" "$master" "$master_sha" "$stock" "$stock_sha" "$out/$name" ROOT_COORDINATED_CONTENT_BOUND_STRUCTURAL_RECONSTRUCTION_ONLY >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/$name" && -f "$out/actual-distinct-structural-native-reconstruction-receipt.json" ]]
sha256sum "$out/$name" "$out/${name%.blend}.author.json" "$out/actual-distinct-structural-native-reconstruction-receipt.json"
