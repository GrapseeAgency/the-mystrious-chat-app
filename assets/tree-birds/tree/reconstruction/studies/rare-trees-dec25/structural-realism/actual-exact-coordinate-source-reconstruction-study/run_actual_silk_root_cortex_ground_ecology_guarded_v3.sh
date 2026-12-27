#!/usr/bin/env bash
# Root-only distinct actual native artist stage, independent stock.
set -euo pipefail
umask 077
[[ $# == 6 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_ROOT_CORTEX_GROUND_ECOLOGY_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ && "$6" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";ps="$5";fs="$6";[[ "$permit" == ROOT_COORDINATED_SILK_ROOT_CORTEX_GROUND_ECOLOGY_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_root_cortex_and_ground_ecology_v3.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 1273159e407b957eac40304bd2ef2768bfc88b6281348bad06a4a1afc3398be4 ]]
[[ "$(sha256sum "$D/build_actual_silk_root_cortical_relief_material_v1.py"|cut -d' ' -f1)" == 11d470dba2de4a68637336980a9faa3661ee1b596ed6dbefcffe29622eefa939 ]]
[[ "$(sha256sum "$D/actual_silk_artist_shader_signature_v1.py"|cut -d' ' -f1)" == 2bec3ce96de1c7d575a12faa60564fdd052103a56daaaf96c638055b65c36eb6 ]]
[[ "$(sha256sum "$D/build_actual_silk_ecological_soil_and_grass_materials_v2.py"|cut -d' ' -f1)" == 2b824ebee1f2fec81c3b214f29c7533b11b9eae0d116fb77d2d9f92b9d742e6b ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
plan="$D/actual-silk-ecological-groundcover-source-v1/actual-silk-ecological-groundcover-source-receipt-v1.json";full="$D/actual-silk-ecological-groundcover-full-face-source-v1.json"
[[ "$ps" == adc9be9918318f44d911e8f20126a023abcb7236667bd5808079b4b9cce86f79 && "$fs" == b2d3f33de56dc22849fbecd814b984665e0d23ce91d2368112022ecfd847431c ]]
[[ "$(sha256sum "$plan"|cut -d' ' -f1)" == "$ps" && "$(sha256sum "$full"|cut -d' ' -f1)" == "$fs" ]]
if [[ "$mode" == author ]];then
 m="$D/actual-silk-integrated-cortical-bark-native-v1/Persian-Silk-Integrated-Cortical-Bark-v1.blend"
 r="$D/actual-silk-integrated-cortical-bark-native-stock-v1/actual-integrated-cortical-bark-stock-receipt.json"
 o="$D/actual-silk-root-cortex-ground-ecology-native-v1"
 result="$o/Persian-Silk-Root-Cortex-Ground-Ecology-v1.blend";wall=220
else
 m="$D/actual-silk-root-cortex-ground-ecology-native-v1/Persian-Silk-Root-Cortex-Ground-Ecology-v1.blend"
 r="$D/actual-silk-root-cortex-ground-ecology-native-v1/actual-silk-root-cortex-ground-ecology-author-receipt.json"
 o="$D/actual-silk-root-cortex-ground-ecology-native-stock-v1"
 result="$o/actual-silk-root-cortex-ground-ecology-stock-receipt.json";wall=180
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s "${wall}s" python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$m" "$ms" "$rs" "$plan" "$ps" "$full" "$fs" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]];then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
