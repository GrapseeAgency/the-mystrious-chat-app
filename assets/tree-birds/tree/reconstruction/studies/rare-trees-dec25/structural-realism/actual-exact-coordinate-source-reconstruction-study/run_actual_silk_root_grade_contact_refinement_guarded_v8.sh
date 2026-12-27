#!/usr/bin/env bash
# Root only actual independently proven no-new-penetration grade delta.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_ROOT_PHYSICAL_GRADE_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";sp="$5";[[ "$permit" == ROOT_COORDINATED_SILK_ROOT_PHYSICAL_GRADE_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)";G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_root_grade_contact_refinement_v8.py";BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 971120c68de78c537d1000b05e62b796173b496ac747e32c002b9403afe77122 && "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd && "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
seal="$D/ACTUAL-SILK-ROOT-GRADE-CONTACT-NO-NEW-PENETRATION-DELTA-SOURCE-SEAL-v7.json";[[ "$sp" == dfa9c64dc086915fb824451c30baaf6b17530c57dc9f63f0df06a1cf3c49eabc && "$(sha256sum "$seal"|cut -d' ' -f1)" == "$sp" ]]
python3 -B - "$seal" <<'PYCK'
from pathlib import Path
import sys,json,hashlib
p=Path(sys.argv[1]);r=json.loads(p.read_bytes());assert r['actual_root_grade_complete_delta_source_pass'] and r['actual_no_new_physical_penetration_inherited_legacy_grass_monotone_pass'] and not r['actual_legacy_original_grass_disjoint_claimed']
for x in r['actual_source_receipts']:assert hashlib.sha256((p.parent/x['path']).read_bytes()).hexdigest()==x['sha256']
PYCK
if [[ "$mode" == author ]];then
 m="$D/actual-silk-root-noncellular-cortex-native-v1/Persian-Silk-Root-Noncellular-Cortex-v1.blend";r="$D/actual-silk-root-noncellular-cortex-native-stock-v1/actual-silk-root-noncellular-cortex-stock-receipt.json"
 o="$D/actual-silk-root-physical-grade-native-v7";result="$o/Persian-Silk-Root-Physical-Grade-v7.blend";wall=220
else
 m="$D/actual-silk-root-physical-grade-native-v7/Persian-Silk-Root-Physical-Grade-v7.blend";r="$D/actual-silk-root-physical-grade-native-v7/actual-silk-root-physical-grade-author-receipt.json"
 o="$D/actual-silk-root-physical-grade-native-stock-v7";result="$o/actual-silk-root-physical-grade-stock-receipt.json";wall=180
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
