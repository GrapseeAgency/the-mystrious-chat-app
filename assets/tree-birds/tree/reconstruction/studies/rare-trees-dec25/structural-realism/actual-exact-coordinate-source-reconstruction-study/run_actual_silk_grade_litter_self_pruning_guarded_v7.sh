#!/usr/bin/env bash
# Root-only independent true self-pruning editable author/stock.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_LOW_BRANCH_SELF_PRUNING_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";sealsha="$5"
[[ "$permit" == ROOT_COORDINATED_SILK_LOW_BRANCH_SELF_PRUNING_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_low_branch_self_pruning_v7.py";H="$D/build_actual_silk_low_branch_scar_material_v6.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 11cacb3fcaa1808b5304a2bf03ef04f2c378a171285e5ef541cb4495dd365831 && "$(sha256sum "$H"|cut -d' ' -f1)" == b674cb333bdc7705e3d8862e68dc6a2fb0ab4315592f8381ab953b991ef6d64b ]]
[[ "$(sha256sum "$D/actual_silk_grass_litter_local_source_native_helper_v1.py"|cut -d' ' -f1)" == 154ae84e145352f85ae18a867bab4784f04c9f595e25e3d47c91ee02d607b912 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
seal="$D/ACTUAL-SILK-GRADE-LITTER-SOURCE-COMPOSITION-SEAL-v7.json"
[[ "$sealsha" == e5282369d3dd699645f5a47cf2f87ceea91608089a12136076384a9e7cf21410 && "$(sha256sum "$seal"|cut -d' ' -f1)" == "$sealsha" ]]
python3 -B - "$seal" <<'PYCK'
from pathlib import Path
import sys,json,hashlib
p=Path(sys.argv[1]);r=json.loads(p.read_bytes())
assert r['actual_grade_litter_source_composition_pass']
for name,key in [('ACTUAL-SILK-ROOT-GRADE-CONTACT-NO-NEW-PENETRATION-DELTA-SOURCE-SEAL-v7.json','actual_grade_delta_source_seal_sha256'),('ACTUAL-SILK-LOW-BRANCH-LITTER-ECOLOGY-FULL-SOURCE-SEAL-v5.json','actual_litter_source_seal_sha256'),('actual-silk-grade-litter-source-composition-v7.json','actual_grade_litter_delta_receipt_sha256')]:assert hashlib.sha256((p.parent/name).read_bytes()).hexdigest()==r[key]
PYCK
if [[ "$mode" == author ]];then
 m="$D/actual-silk-root-physical-grade-native-v7/Persian-Silk-Root-Physical-Grade-v7.blend"
 r="$D/actual-silk-root-physical-grade-native-stock-v7/actual-silk-root-physical-grade-stock-receipt.json"
 o="$D/actual-silk-grade-litter-self-pruning-native-v7"
 result="$o/Persian-Silk-Grade-Litter-Self-Pruning-v7.blend";wall=220
else
 m="$D/actual-silk-grade-litter-self-pruning-native-v7/Persian-Silk-Grade-Litter-Self-Pruning-v7.blend"
 r="$D/actual-silk-grade-litter-self-pruning-native-v7/actual-low-branch-self-pruning-author-receipt.json"
 o="$D/actual-silk-grade-litter-self-pruning-native-stock-v7"
 result="$o/actual-low-branch-self-pruning-stock-receipt.json";wall=180
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s "${wall}s" python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$m" "$ms" "$rs" "$seal" "$sealsha" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]]; then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
