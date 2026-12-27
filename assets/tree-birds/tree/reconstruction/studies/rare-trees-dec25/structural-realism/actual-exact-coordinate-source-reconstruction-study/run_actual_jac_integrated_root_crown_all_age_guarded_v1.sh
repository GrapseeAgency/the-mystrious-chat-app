#!/usr/bin/env bash
# Root-only distinct all-age actual integrated crown native author/stock.
set -euo pipefail
umask 077
[[ $# == 6 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_JAC_INTEGRATED_ROOT_CROWN_ALL_AGE_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ && "$6" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";sealsha="$5";opticsha="$6"
[[ "$permit" == ROOT_COORDINATED_JAC_INTEGRATED_ROOT_CROWN_ALL_AGE_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_jac_integrated_root_crown_all_age_v2.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 7ab3df90095c516e7eec5a67c17fc61e8edbc4f9a4d6f69cfa2cc6277f693f3e ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
seal="$D/ACTUAL-JAC-INTEGRATED-ROOT-CROWN-ALL-AGE-FULL-SOURCE-SEAL-v1.json"
optic="$D/actual-jac-integrated-root-crown-mature-rootmacro-scout6-candidate-v1/actual-native-jac-integrated-root-crown-scout6-receipt.json"
[[ "$(sha256sum "$seal"|cut -d' ' -f1)" == "$sealsha" && "$(sha256sum "$optic"|cut -d' ' -f1)" == "$opticsha" ]]
# Actual paired six-sample geometry diagnostics. Validate identical optical settings, actual
# native saved PNG hashes and both process exit receipts before author.
baseoptic="$D/actual-jac-integrated-root-crown-mature-rootmacro-scout6-baseline-v1/actual-native-jac-integrated-root-crown-scout6-receipt.json"
[[ "$(cat "$(dirname "$baseoptic")-state/exit-code.txt")" == 0 && "$(cat "$(dirname "$optic")-state/exit-code.txt")" == 0 ]]
python3 -B - "$baseoptic" "$optic" <<'PYCHECK'
from pathlib import Path
import sys,json,hashlib
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
b,c=map(Path,sys.argv[1:]);B=json.loads(b.read_bytes());C=json.loads(c.read_bytes())
assert B['mode']=='baseline' and C['mode']=='candidate' and C['actual_prior_paired_baseline_sha256']==sha(b)
assert B['actual_png_sha256']==sha(b.parent/'actual-native-jac-integrated-root-crown-scout6.png') and C['actual_png_sha256']==sha(c.parent/'actual-native-jac-integrated-root-crown-scout6.png')
assert C['actual_new_native_vertices']==4225 and C['actual_new_native_faces']==4357 and len(C['actual_original_six_roots_replaced_only_in_memory'])==6
A=dict(C['settings']);assert A['no_unrelated_actor_omissions']
assert A==B['settings'] and A['dimensions']==[384,384] and A['samples']==6 and A['frame']==474
PYCHECK

if [[ "$mode" == author ]];then
 m="$D/actual-jac-grounded-root-upper-host-native-v1/Cerrado-Jacaranda-Rebuilt-Grounded-Root-Upper-Host-v1.blend"
 r="$D/actual-jac-grounded-root-upper-host-native-stock-v1/actual-jac-grounded-root-upper-host-stock-receipt.json"
 o="$D/actual-jac-integrated-root-crown-all-age-native-v1"
 result="$o/Cerrado-Jacaranda-Integrated-Root-Crown-All-Age-v1.blend";wall=300
else
 m="$D/actual-jac-integrated-root-crown-all-age-native-v1/Cerrado-Jacaranda-Integrated-Root-Crown-All-Age-v1.blend"
 r="$D/actual-jac-integrated-root-crown-all-age-native-v1/actual-integrated-root-crown-all-age-author-receipt.json"
 o="$D/actual-jac-integrated-root-crown-all-age-native-stock-v1"
 result="$o/actual-integrated-root-crown-all-age-stock-receipt.json";wall=300
fi
[[ "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
s="$o-state";[[ ! -e "$o" && ! -e "$s" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$o" "$s" "$s/home" "$s/cache" "$s/config" "$s/tmp"
set +e
env HOME="$s/home" TMPDIR="$s/tmp" BLENDER_USER_CONFIG="$s/config" XDG_CACHE_HOME="$s/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s "${wall}s" python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$m" --python-exit-code 17 --python "$P" -- "$mode" "$m" "$ms" "$rs" "$seal" "$sealsha" "$optic" "$opticsha" "$result" "$permit" >"$s/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$s/exit-code.txt";sha256sum "$s/native.log"
[[ "$rc" == 0 && -f "$result" && "$(sha256sum "$m"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$r"|cut -d' ' -f1)" == "$rs" ]]
if [[ "$mode" == author ]]; then [[ "$(find "$o" -type f|wc -l)" == 3 ]];else [[ "$(find "$o" -type f|wc -l)" == 1 ]];fi
sha256sum "$o"/*
