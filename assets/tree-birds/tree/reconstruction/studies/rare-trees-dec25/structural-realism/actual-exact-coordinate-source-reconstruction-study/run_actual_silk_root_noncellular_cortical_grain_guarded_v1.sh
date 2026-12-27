#!/usr/bin/env bash
# Root-only new actual non-cellular cortex artist from exact ecology stock.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_ROOT_NONCELLULAR_CORTEX_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";[[ "$permit" == ROOT_COORDINATED_SILK_ROOT_NONCELLULAR_CORTEX_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_root_noncellular_cortical_grain_v1.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 8b5e1f9085c96a369b638150dbe8aca06695d3e1354a6390a034ceb38c2ac035 && "$(sha256sum "$D/build_actual_silk_root_noncellular_cortical_grain_v4.py"|cut -d' ' -f1)" == fb61ed65f797274cb5d27aaae56f59b21c97f95f9630458ab34998493a51ddd1 ]]
[[ "$(sha256sum "$D/native_actual_silk_root_cortex_and_ground_ecology_v3.py"|cut -d' ' -f1)" == 1273159e407b957eac40304bd2ef2768bfc88b6281348bad06a4a1afc3398be4 && "$(sha256sum "$D/actual_silk_artist_shader_signature_v1.py"|cut -d' ' -f1)" == 2bec3ce96de1c7d575a12faa60564fdd052103a56daaaf96c638055b65c36eb6 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
if [[ "$mode" == author ]];then
 m="$D/actual-silk-root-cortex-ground-ecology-native-v1/Persian-Silk-Root-Cortex-Ground-Ecology-v1.blend"
 r="$D/actual-silk-root-cortex-ground-ecology-native-stock-v1/actual-silk-root-cortex-ground-ecology-stock-receipt.json"
 [[ "$ms" == d7be6f81e62665dce840cf26c0e32fe4c167fba3d2a169ad8a9e837b076b81c4 && "$rs" == ba54deeae03e8ba8f128f6080fa805d542176f670f99df53b7a59a0ab35126ee ]]
 o="$D/actual-silk-root-noncellular-cortex-native-v1";result="$o/Persian-Silk-Root-Noncellular-Cortex-v1.blend";wall=180
else
 m="$D/actual-silk-root-noncellular-cortex-native-v1/Persian-Silk-Root-Noncellular-Cortex-v1.blend"
 r="$D/actual-silk-root-noncellular-cortex-native-v1/actual-silk-root-noncellular-cortex-author-receipt.json"
 o="$D/actual-silk-root-noncellular-cortex-native-stock-v1";result="$o/actual-silk-root-noncellular-cortex-stock-receipt.json";wall=150
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]];exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s "${wall}s" python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$m" "$ms" "$rs" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]];then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
