#!/usr/bin/env bash
# Root only. Same integrated source root geometry, actual native artist macros.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(baseline|cortex|ecology)$ && "$2" == ROOT_COORDINATED_SILK_ROOT_ARTIST_PAIRED_SCOUT6_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";ss="$4";prior="$5"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/render_actual_silk_root_cortex_ground_artist_paired_scout6_v1.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == a45dd86b30b2135346d0bb56b4d060f1f6573b9b8a1dc66d57b9c8aa5a16841b ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
if [[ "$mode" == baseline ]];then
 master="$D/actual-silk-integrated-root-crown-all-age-native-v5/Persian-Silk-Integrated-Root-Crown-All-Age-v5.blend"
 stock="$D/actual-silk-integrated-root-crown-all-age-native-stock-v5/actual-integrated-root-crown-all-age-stock-receipt.json"
 [[ "$ms" == ddeb1baf2837ee63a5fab265731701d68e3772e0e80cc8bc2e28afc5cb2d3013 && "$ss" == 1b5c835f9487638559d4ba435de231a6182280d7a4616b1817761db4dc8f7ce3 && "$prior" == "$(printf '%064d' 0)" ]]
elif [[ "$mode" == cortex ]];then
 master="$D/actual-silk-integrated-cortical-bark-native-v1/Persian-Silk-Integrated-Cortical-Bark-v1.blend"
 stock="$D/actual-silk-integrated-cortical-bark-native-stock-v1/actual-integrated-cortical-bark-stock-receipt.json"
else
 master="$D/actual-silk-root-cortex-ground-ecology-native-v1/Persian-Silk-Root-Cortex-Ground-Ecology-v1.blend"
 stock="$D/actual-silk-root-cortex-ground-ecology-native-stock-v1/actual-silk-root-cortex-ground-ecology-stock-receipt.json"
fi
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" ]]
if [[ "$mode" != baseline ]];then
 p="$D/actual-silk-root-artist-paired-scout6-baseline-v1/actual-silk-root-artist-scout6-receipt.json"
 [[ -f "$p" && "$(sha256sum "$p"|cut -d' ' -f1)" == "$prior" && "$(cat "$(dirname "$p")-state/exit-code.txt")" == 0 ]]
fi
out="$D/actual-silk-root-artist-paired-scout6-$mode-v1";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$mode" "$master" "$ms" "$stock" "$ss" "$prior" "$out" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-silk-root-artist-scout6.png" && -f "$out/actual-silk-root-artist-scout6-receipt.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" ]]
[[ "$(find "$out" -type f|wc -l)" == 2 ]]
sha256sum "$out"/*
