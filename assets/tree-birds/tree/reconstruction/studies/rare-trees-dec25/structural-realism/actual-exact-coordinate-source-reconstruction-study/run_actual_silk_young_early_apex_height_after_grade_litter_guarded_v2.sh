#!/usr/bin/env bash
# Root only exact young Silk true height and safe apex from independent fine grain V5 source.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_YOUNG_APEX_HEIGHT_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";sp="$5";[[ "$permit" == ROOT_COORDINATED_SILK_YOUNG_APEX_HEIGHT_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)";G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_young_early_apex_height_v2.py";BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 93ead95cb47a17e7ef4b85c067ad7d525589017dd737d5edc50c17fee5935dcb && "$(sha256sum "$D/build_actual_silk_young_height_owner_geometry_v1.py"|cut -d' ' -f1)" == e4aad02f7a946a3613310068c405e265da35e860ef17eded9cd5ca8aa97bd494 ]]
[[ "$(sha256sum "$D/native_actual_silk_early_apical_bud_local_delta_v3.py"|cut -d' ' -f1)" == 59fbb864acc5fc08270bdcbae44efe5f29cd139f5f48a6933aab8282f17e896d && "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd && "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
seal="$D/ACTUAL-SILK-YOUNG-EARLY-APEX-HEIGHT-FULL-SOURCE-SEAL-v2.json";[[ "$sp" == cfb22384b01f4eba3f1cadec7a340ab8d136e45202e048015009267b347c523a && "$(sha256sum "$seal"|cut -d' ' -f1)" == "$sp" ]]
python3 -B - "$seal" <<'PYCK'
from pathlib import Path
import sys,json,hashlib
p=Path(sys.argv[1]);r=json.loads(p.read_bytes());assert r['actual_source_young_and_safe_apex_composition_pass'] and r['actual_original_inherited_contact_identities_affected']==1081 and r['actual_original_additive_basal_source_exact_all_43_halfdates']
for x in r['actual_source_receipts']:assert hashlib.sha256((p.parent/x['path']).read_bytes()).hexdigest()==x['sha256']
PYCK
if [[ "$mode" == author ]];then
 m="$D/actual-silk-grade-litter-self-pruning-native-v7/Persian-Silk-Grade-Litter-Self-Pruning-v7.blend";r="$D/actual-silk-grade-litter-self-pruning-native-stock-v7/actual-low-branch-self-pruning-stock-receipt.json"
 o="$D/actual-silk-young-apex-height-native-v2";result="$o/Persian-Silk-Young-Apex-Height-v2.blend";wall=250
else
 m="$D/actual-silk-young-apex-height-native-v2/Persian-Silk-Young-Apex-Height-v2.blend";r="$D/actual-silk-young-apex-height-native-v2/actual-silk-young-apex-height-author-receipt.json"
 o="$D/actual-silk-young-apex-height-native-stock-v2";result="$o/actual-silk-young-apex-height-stock-receipt.json";wall=200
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
