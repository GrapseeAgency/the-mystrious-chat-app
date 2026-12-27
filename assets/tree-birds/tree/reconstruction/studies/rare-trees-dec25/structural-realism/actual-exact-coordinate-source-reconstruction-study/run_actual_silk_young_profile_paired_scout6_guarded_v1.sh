#!/usr/bin/env bash
# Root only same actual native profile camera early biological height diagnostic.
set -euo pipefail
umask 077
[[ $# == 6 && "$1" =~ ^(baseline|young)$ && "$2" =~ ^(1|43\.5|115|221)$ && "$3" == ROOT_COORDINATED_SILK_YOUNG_PROFILE_MATCHED_SCOUT6_ONLY && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ && "$6" =~ ^[a-f0-9]{64}$ ]]
mode="$1";frame="$2";permit="$3";ms="$4";ss="$5";prior="$6";D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)";P="$D/render_actual_silk_young_profile_paired_scout6_v1.py";G="$B/no_network_official_blender_432_exec.py";BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 8d872b647ea41a4ab413f736243a6716c0fac739a7264b300388fe215fc7bcca && "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd && "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
if [[ "$mode" == baseline ]];then
 m="$D/actual-silk-root-cortex-ground-ecology-native-v1/Persian-Silk-Root-Cortex-Ground-Ecology-v1.blend";s="$D/actual-silk-root-cortex-ground-ecology-native-stock-v1/actual-silk-root-cortex-ground-ecology-stock-receipt.json";[[ "$ms" == d7be6f81e62665dce840cf26c0e32fe4c167fba3d2a169ad8a9e837b076b81c4 && "$ss" == ba54deeae03e8ba8f128f6080fa805d542176f670f99df53b7a59a0ab35126ee && "$prior" == "$(printf '%064d' 0)" ]]
else
 m="$D/actual-silk-young-apex-height-native-v2/Persian-Silk-Young-Apex-Height-v2.blend";s="$D/actual-silk-young-apex-height-native-stock-v2/actual-silk-young-apex-height-stock-receipt.json"
 p="$D/actual-silk-young-profile-scout6-baseline-f${frame/./p}/actual-silk-young-profile-receipt.json";[[ "$(sha256sum "$p"|cut -d' ' -f1)" == "$prior" && "$(cat "$(dirname "$p")-state/exit-code.txt")" == 0 ]]
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$s"|cut -d' ' -f1)" == "$ss" ]]
o="$D/actual-silk-young-profile-scout6-$mode-f${frame/./p}";state="$o-state";[[ ! -e "$o" && ! -e "$state" ]];exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$state" "$state/home" "$state/cache" "$state/config" "$state/tmp"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$frame" "$m" "$ms" "$s" "$ss" "$prior" "$o" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$o/actual-silk-young-profile.png" && -f "$o/actual-silk-young-profile-receipt.json" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$s"|cut -d' ' -f1)" == "$ss" ]]
[[ "$(find "$o" -type f|wc -l)" == 2 ]]
sha256sum "$o"/*
