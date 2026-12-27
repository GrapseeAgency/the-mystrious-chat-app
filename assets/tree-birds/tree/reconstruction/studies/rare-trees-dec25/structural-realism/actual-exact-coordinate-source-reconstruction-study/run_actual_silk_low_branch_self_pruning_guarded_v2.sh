#!/usr/bin/env bash
# Root-only independent true self-pruning editable author/stock.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(author|stock)$ && "$2" =~ ^ROOT_COORDINATED_SILK_LOW_BRANCH_SELF_PRUNING_(AUTHOR|STOCK)_ONLY$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ ]]
mode="$1";permit="$2";ms="$3";rs="$4";sealsha="$5"
[[ "$permit" == ROOT_COORDINATED_SILK_LOW_BRANCH_SELF_PRUNING_${mode^^}_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
G="$B/no_network_official_blender_432_exec.py";P="$D/native_actual_silk_low_branch_self_pruning_v5.py";H="$D/build_actual_silk_low_branch_scar_material_v5.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == e57f8575ae65eefb34e0dfc7bb4e2af88b90890510042bffde369952bb341f55 && "$(sha256sum "$H"|cut -d' ' -f1)" == 1cd5fb248ebfc41a79bf6f7667549f2190bcec8bc2f2ea0d652d60d6f35cefa9 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
seal="$D/ACTUAL-SILK-LOW-BRANCH-SELF-PRUNING-FULL-SOURCE-SEAL-v1.json"
[[ "$sealsha" == c9bc5411173e222e6d439924c2a1f1bd96776cde917648d6856e2b3b53d24f71 && "$(sha256sum "$seal"|cut -d' ' -f1)" == "$sealsha" ]]
python3 -B - "$seal" <<'PYCK'
from pathlib import Path
import sys,json,hashlib
p=Path(sys.argv[1]);r=json.loads(p.read_bytes())
assert r['actual_complete_low_branch_source_seal_pass']and r['actual_all_retained_wood_leaves_reproduction_and_ground_pass']
for w in r['actual_source_receipts']:assert hashlib.sha256((p.parent/w['path']).read_bytes()).hexdigest()==w['sha256']
PYCK
if [[ "$mode" == author ]];then
 m="$D/actual-silk-integrated-cortical-bark-native-v1/Persian-Silk-Integrated-Cortical-Bark-v1.blend"
 r="$D/actual-silk-integrated-cortical-bark-native-stock-v1/actual-integrated-cortical-bark-stock-receipt.json"
 o="$D/actual-silk-low-branch-self-pruning-native-v1"
 result="$o/Persian-Silk-Actual-Low-Branch-Self-Pruning-v1.blend";wall=220
else
 m="$D/actual-silk-low-branch-self-pruning-native-v1/Persian-Silk-Actual-Low-Branch-Self-Pruning-v1.blend"
 r="$D/actual-silk-low-branch-self-pruning-native-v1/actual-low-branch-self-pruning-author-receipt.json"
 o="$D/actual-silk-low-branch-self-pruning-native-stock-v1"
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
