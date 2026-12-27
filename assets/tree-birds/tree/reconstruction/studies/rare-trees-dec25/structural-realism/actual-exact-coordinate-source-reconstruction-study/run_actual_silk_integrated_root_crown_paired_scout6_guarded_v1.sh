#!/usr/bin/env bash
# Root only. Distinct explicit paired 6spp geometry scouts, same 175s cap.
set -euo pipefail
umask 077
[[ $# == 7 && "$1" =~ ^(baseline|candidate)$ && "$2" == ROOT_COORDINATED_SILK_INTEGRATED_ROOT_CROWN_MATURE_PAIRED_SCOUT6_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ && "$6" =~ ^[a-f0-9]{64}$ && "$7" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";ss="$4";ps="$5";cs="$6";prior="$7"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/render_actual_silk_integrated_root_crown_paired_scout6_v1.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 4fb469463f90097e58804dff586fc95519b728811d25ccf1d5e1fcbeceea4363 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
failed="$D/actual-silk-integrated-root-crown-mature-rootmacro-native-v3-materialfix-v2-state"
[[ "$(cat "$failed/exit-code.txt")" == 124 && "$(sha256sum "$failed/native.log"|cut -d' ' -f1)" == f0885d938b444e466e737e2c4a39d160bc3415d761c5079624d4cdd71e93fa02 ]]
master="$D/actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend";stock="$D/actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json"
plan="$D/actual-silk-integrated-root-crown-mature-f738-v3/actual-silk-integrated-root-crown-mature-f738-source-v3.json";contact="$D/actual-silk-integrated-root-crown-mature-f738-contacts-v3.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" && "$(sha256sum "$plan"|cut -d' ' -f1)" == "$ps" && "$(sha256sum "$contact"|cut -d' ' -f1)" == "$cs" ]]
if [[ "$mode" == baseline ]];then [[ "$prior" == "$(printf '%064d' 0)" ]];else
 p="$D/actual-silk-integrated-root-crown-mature-rootmacro-scout6-baseline-v1/actual-native-integrated-root-crown-scout6-receipt.json"
 [[ -f "$p" && "$(sha256sum "$p"|cut -d' ' -f1)" == "$prior" && "$(cat "$(dirname "$p")-state/exit-code.txt")" == 0 ]]
fi
out="$D/actual-silk-integrated-root-crown-mature-rootmacro-scout6-$mode-v1";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$mode" "$master" "$ms" "$stock" "$ss" "$plan" "$ps" "$contact" "$cs" "$prior" "$out" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-native-integrated-root-crown-scout6.png" && -f "$out/actual-native-integrated-root-crown-scout6-receipt.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" ]]
[[ "$(find "$out" -type f|wc -l)" == 2 ]]
sha256sum "$out"/*
