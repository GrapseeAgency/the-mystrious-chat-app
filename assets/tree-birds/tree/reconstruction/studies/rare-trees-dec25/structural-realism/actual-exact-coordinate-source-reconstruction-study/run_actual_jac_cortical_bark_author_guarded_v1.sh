#!/usr/bin/env bash
# Root only, one bounded no-save/no-render native runtime feasibility probe.
set -euo pipefail
umask 077
[[ $# == 3 && "$1" == ROOT_COORDINATED_JAC_CORTICAL_BARK_SOURCE_AUTHOR_ONLY && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
permit="$1"; master_sha="$2"; stock_sha="$3"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/author_actual_jac_cortical_bark_v1.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == e31ac5390994dc9b1099d3288b82260c434eab73e72eb21d371fa93908752efb ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/actual-jac-bark-cortical-source-v1/actual-jac-bark-cortical-source-receipt.json" | cut -d' ' -f1)" == b28735b5cce9145879892cef4be987b6105b8cc41741d9eaa49120762aef0b84 ]]
[[ "$(sha256sum "$D/actual-jac-bark-cortical-source-v1/actual-jac-bark-cortical-atlas-v1.npz" | cut -d' ' -f1)" == 51cd1e4f63f1c79f1b7cde66bf7911990145d3f30db441406cc229671b16e28b ]]
[[ "$(sha256sum "$D/ACTUAL-JAC-GROUNDED-EARLY-ROOT-HALFDATE-FINAL-v1.json" | cut -d' ' -f1)" == 093f2c2ef4c3ace09359bf7e91b3687ea469cfa1a7d87a09682e279f23a688cd ]]
[[ "$(sha256sum "$D/actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-source-receipt.json" | cut -d' ' -f1)" == 9104499655fb7e82a0c0ea40df9cfa5840cc602fa5ca5a2b291bd63cc60b319e ]]
[[ "$(sha256sum "$D/build_actual_jac_cortical_bark_material_v1.py"|cut -d' ' -f1)" == 8334d44bdff385a10a76f11426a3aaeeff0163f90b77518f35177cee0a678ddf ]]
master="$D/actual-jac-grounded-root-upper-host-native-v1/Cerrado-Jacaranda-Rebuilt-Grounded-Root-Upper-Host-v1.blend"
stock="$D/actual-jac-grounded-root-upper-host-native-stock-v1/actual-jac-grounded-root-upper-host-stock-receipt.json"
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock" | cut -d' ' -f1)" == "$stock_sha" ]]
out="$D/actual-jac-cortical-bark-native-v1";state="$out-state";name="Cerrado-Jacaranda-Rebuilt-Cortical-Bark-v1.blend";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 270s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$master" "$master_sha" "$stock_sha" "$out/$name" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/$name" && -f "$out/${name%.blend}.author.json" && -f "$out/actual-jac-cortical-material-author-receipt.json" ]]
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock" | cut -d' ' -f1)" == "$stock_sha" ]]
[[ "$(find "$out" -type f | wc -l)" == 3 ]]
sha256sum "$out/$name" "$out/${name%.blend}.author.json" "$out/actual-jac-cortical-material-author-receipt.json"
