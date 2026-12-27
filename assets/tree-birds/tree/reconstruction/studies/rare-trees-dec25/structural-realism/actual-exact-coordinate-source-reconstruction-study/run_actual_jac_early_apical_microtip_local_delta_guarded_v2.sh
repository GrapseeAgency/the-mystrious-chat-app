#!/usr/bin/env bash
# Root-only actual early Jac latent source and precise Leaf0004 material seat.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_JAC_EARLY_APICAL_MICROTIP_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";[[ "$permit" == ROOT_COORDINATED_JAC_EARLY_APICAL_MICROTIP_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_jac_early_apical_microtip_local_delta_v2.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == d008c517b8b31ac04c4e7889cb34430189eb8e0b03d1378d2eac857c48a6be9f ]]
[[ "$(sha256sum "$D/actual_jac_microtip_leaf0004_native_source_helper_v1.py"|cut -d' ' -f1)" == 1f8f51a583803d9b5600e83afe732a72a77895a235a452dcf6ecb8f2624f731e ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
seal="$D/ACTUAL-JAC-EARLY-APICAL-MICROTIP-STRUCTURAL-SUBFRAME-SOURCE-SEAL-v2.json";sp=c91eedacaf714722e11d02593854036cc73919017eaddd76c3e1b58115f376a4
[[ "$(sha256sum "$seal"|cut -d' ' -f1)" == "$sp" ]]
[[ "$(sha256sum "$D/actual-jac-early-apical-microtip-structural-leaf-subframe-contacts-v5.json"|cut -d' ' -f1)" == 1a12b2e47484456ee0f30c3bb8e1670844ff6881e409544cf292c8fa7794cee5 ]]
if [[ "$mode" == author ]];then
 m="$D/actual-jac-integrated-root-crown-all-age-native-v1/Cerrado-Jacaranda-Integrated-Root-Crown-All-Age-v1.blend"
 r="$D/actual-jac-integrated-root-crown-all-age-native-stock-v1/actual-integrated-root-crown-all-age-stock-receipt.json"
 o="$D/actual-jac-early-apical-microtip-native-v2";result="$o/Cerrado-Jacaranda-Early-Apical-Microtip-v2.blend";wall=220
else
 m="$D/actual-jac-early-apical-microtip-native-v2/Cerrado-Jacaranda-Early-Apical-Microtip-v2.blend"
 r="$D/actual-jac-early-apical-microtip-native-v2/actual-native-jac-early-apical-microtip-author-receipt.json"
 o="$D/actual-jac-early-apical-microtip-native-stock-v2";result="$o/actual-native-jac-early-apical-microtip-stock-receipt.json";wall=180
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]];exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s "${wall}s" python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$m" "$ms" "$rs" "$seal" "$sp" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]];then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
