#!/usr/bin/env bash
# Root only: exact same f738 actual earlier ecology geometry/grass/camera, new fine grain.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" == ROOT_COORDINATED_SILK_ROOT_ARTIST_PAIRED_SCOUT6_ONLY && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" == 4be1dd5f5728b193d6e535328ab7889f511c70c94a4fb08a268e23a53deaa5bb ]]
permit="$1";ms="$2";ss="$3";prior="$4";D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/render_actual_silk_root_noncellular_cortex_paired_scout6_v1.py";G="$B/no_network_official_blender_432_exec.py";BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 66b89cf3bbaf17ac1c1d85a5862d3264b576e5a6920ed6605c93279769a82bd9 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd && "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
master="$D/actual-silk-root-noncellular-cortex-native-v1/Persian-Silk-Root-Noncellular-Cortex-v1.blend"
stock="$D/actual-silk-root-noncellular-cortex-native-stock-v1/actual-silk-root-noncellular-cortex-stock-receipt.json"
p="$D/actual-silk-root-artist-paired-scout6-ecology-v1/actual-silk-root-artist-scout6-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" && "$(sha256sum "$p"|cut -d' ' -f1)" == "$prior" && "$(cat "$(dirname "$p")-state/exit-code.txt")" == 0 ]]
out="$D/actual-silk-root-artist-paired-scout6-finegrain-v1";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]];exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- finegrain "$master" "$ms" "$stock" "$ss" "$prior" "$out" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-silk-root-artist-scout6.png" && -f "$out/actual-silk-root-artist-scout6-receipt.json" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" ]]
[[ "$(find "$out" -type f|wc -l)" == 2 ]]
sha256sum "$out"/*
