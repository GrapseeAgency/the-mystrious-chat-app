#!/usr/bin/env bash
# Root only, one bounded no-save/no-render native runtime feasibility probe.
set -euo pipefail
umask 077
[[ $# == 3 && "$1" == ROOT_COORDINATED_SILK_CORTICAL_BARK_SOURCE_AUTHOR_ONLY && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
permit="$1"; master_sha="$2"; stock_sha="$3"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/author_actual_silk_cortical_bark_v1.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == ea2558e1c62fb5a70d4897bd867651622e203559dbe7e98d065e7432c026fdc3 ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
[[ "$(sha256sum "$D/actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-source-receipt.json" | cut -d' ' -f1)" == ecffd92f4c89b5d06673536f231bd169d486c4ef0bb5eb5f8dd367e63fe7972a ]]
[[ "$(sha256sum "$D/actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-atlas-v1.npz" | cut -d' ' -f1)" == 858a62246b49848c7857f02fde9091c9db670d8c7475bd4356a15becf9500494 ]]
[[ "$(sha256sum "$D/ACTUAL-SILK-RECONSTRUCTED-ROOT-UPPER-FOCAL-SEAL-v2.json" | cut -d' ' -f1)" == 7e9f16b6e0abe05939bea7d6983d4e2748fd617e61b12d6cb4252d57eb3704e9 ]]
[[ "$(sha256sum "$D/actual-silk-root-upper-continuous-world-merge-v2.json" | cut -d' ' -f1)" == 7c0b8e49f5d9b05bab6cee754506ad2cd3dcd09d39630341858af80bc494711a ]]
master="$D/actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend"
stock="$D/actual-silk-root-upper-diagnostic-native-stock-v1/actual-root-upper-diagnostic-native-stock-receipt.json"
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock" | cut -d' ' -f1)" == "$stock_sha" ]]
out="$D/actual-silk-cortical-bark-native-v1";state="$out-state";name="Persian-Silk-Rebuilt-Cortical-Bark-v1.blend";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$master" "$master_sha" "$stock_sha" "$out/$name" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/$name" && -f "$out/${name%.blend}.author.json" && -f "$out/actual-silk-cortical-material-author-receipt.json" ]]
[[ "$(sha256sum "$master" | cut -d' ' -f1)" == "$master_sha" && "$(sha256sum "$stock" | cut -d' ' -f1)" == "$stock_sha" ]]
[[ "$(find "$out" -type f | wc -l)" == 3 ]]
sha256sum "$out/$name" "$out/${name%.blend}.author.json" "$out/actual-silk-cortical-material-author-receipt.json"
