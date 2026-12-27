#!/usr/bin/env bash
# Root-only meaningful standalone actual living foliage author/stock.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_ACTUAL_JAC_LIVING_FOLIAGE_STAGE_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";[[ "$permit" == ROOT_COORDINATED_ACTUAL_JAC_LIVING_FOLIAGE_STAGE_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/actual-jac-original-native-organ-signatures-pure-v1.json"|cut -d' ' -f1)" == 74a9d87a56d97ef5a2838307e699ce921896c7c6b4d0cdf76f1ad6417210918b ]]
[[ "$(sha256sum "$D/actual-jac-early-original-leaf-source-actions-pure-v3/actual-jac-early-original-leaf-source-actions-receipt-v3.json"|cut -d' ' -f1)" == 644d7c4c55d1a67097029245471ebcb75096f28bbef365e0bfa5e2927aeb1a83 ]]
[[ "$(sha256sum "$D/author_actual_jac_living_foliage_stage_v1.py"|cut -d' ' -f1)" == 9d8219e4ca0635892e3aeb5f162c81124a981f8724300b19438c19d0d7fcec31 ]]
if [[ "$mode" == author ]];then
 P="$D/author_actual_jac_living_foliage_stage_v1.py";pin=9d8219e4ca0635892e3aeb5f162c81124a981f8724300b19438c19d0d7fcec31
 m="$D/actual-jac-living-wood-stage-native-v1/Cerrado-Jacaranda-Living-Wood-Stage-v1.blend"
 r="$D/actual-jac-living-wood-stage-native-stock-v2/actual-jac-living-wood-stage-stock-receipt.json"
 [[ "$ms" == e6921f907bf1bb4ed015826dc2454d5a4c307e7e75d84dc70f88c6a6cc483d2c && "$rs" == 0605af4ed9b6f295e47dc34b3b1ba9ce0eecf7a1e573984364eaa0e176172f97 ]]
 o="$D/actual-jac-living-foliage-stage-native-v1";result="$o/Cerrado-Jacaranda-Living-Foliage-Stage-v1.blend"
else
 P="$D/verify_actual_jac_living_foliage_stage_stock_v1.py";pin=a3d8c1ebe66fe5b4375f98dc5794d4fa234b296a3e01dfd8fcf6cd40f4fe128c
 m="$D/actual-jac-living-foliage-stage-native-v1/Cerrado-Jacaranda-Living-Foliage-Stage-v1.blend"
 r="$D/actual-jac-living-foliage-stage-native-v1/actual-jac-living-foliage-stage-author-receipt.json"
 o="$D/actual-jac-living-foliage-stage-native-stock-v1";result="$o/actual-jac-living-foliage-stage-stock-receipt.json"
fi
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == "$pin" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]];exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$m" "$ms" "$rs" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]];then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
