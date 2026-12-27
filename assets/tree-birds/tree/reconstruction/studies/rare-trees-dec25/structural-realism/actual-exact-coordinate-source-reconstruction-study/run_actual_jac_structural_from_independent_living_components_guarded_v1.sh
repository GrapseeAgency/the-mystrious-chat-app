#!/usr/bin/env bash
# Root-only actual Jac structurally correct archived source from distinct stocked living components.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_ACTUAL_JAC_STRUCTURAL_FROM_COMPONENTS_(ONLY|STOCK_ONLY)$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/reauthor_structural_cambium_from_verified_rebuilt_living_crown_v1.py"|cut -d' ' -f1)" == 5cb643f174c7b7fb6773c90ba0cb3cd3b8c7c3bc3977cd8a057d7abaef5c3e5a ]]
[[ "$(sha256sum "$B/structural-realism/persian-jacaranda-reviewed-v4-v3/author_structural_continuity.py"|cut -d' ' -f1)" == 7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b ]]
[[ "$(sha256sum "$B/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"|cut -d' ' -f1)" == 1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849 ]]
if [[ "$mode" == author ]];then
 [[ "$permit" == ROOT_COORDINATED_ACTUAL_JAC_STRUCTURAL_FROM_COMPONENTS_ONLY ]]
 P="$D/reauthor_actual_jac_structural_from_independent_living_components_v1.py";pin=cd40d55affc7a5932c91cf094d751ea37b4e39718a383ce529eb90ac78e178ee
 m="$D/actual-jac-living-terrain-stage-native-v1/Cerrado-Jacaranda-Living-Terrain-Stage-v1.blend"
 r="$D/actual-jac-living-terrain-stage-native-stock-v1/actual-jac-living-terrain-stage-stock-receipt.json"
 o="$D/actual-rebuilt-structural-cambium-jac-v1";result="$o/Cerrado-Jacaranda-Rebuilt-Structural-v3.blend";args=("$m" "$ms" "$rs" "$result" "$permit")
else
 [[ "$permit" == ROOT_COORDINATED_ACTUAL_JAC_STRUCTURAL_FROM_COMPONENTS_STOCK_ONLY ]]
 P="$D/verify_actual_jac_structural_from_independent_living_components_stock_v1.py";pin=c9e158b68239caf7357aab999db94cdf7940a6c0a5acc095a9a68cb17455fee5
 m="$D/actual-rebuilt-structural-cambium-jac-v1/Cerrado-Jacaranda-Rebuilt-Structural-v3.blend"
 r="$D/actual-rebuilt-structural-cambium-jac-v1/actual-distinct-structural-native-reconstruction-receipt.json"
 o="$D/actual-rebuilt-structural-cambium-jac-stock-v1";result="$o/actual-rebuilt-structural-native-stock-receipt.json";args=(jac "$m" "$ms" "$rs" "$o")
fi
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == "$pin" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]];exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "${args[@]}" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]];then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
