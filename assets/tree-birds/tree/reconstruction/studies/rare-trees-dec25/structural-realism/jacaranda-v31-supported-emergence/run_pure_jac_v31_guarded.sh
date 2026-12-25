#!/bin/bash
# Future single root-assigned provisional Jacaranda V3.1 pure support materialization.
# Supply verified actual V3 master, author, structural receipt, structural NPZ,
# neutral identity and independent native key receipt hashes, then the key receipt path.
set -euo pipefail
umask 077
test "$#" -eq 7
master_sha="$1";author_sha="$2";pre_sha="$3";arrays_sha="$4";identity_sha="$5";keys_sha="$6"
for h in "$master_sha" "$author_sha" "$pre_sha" "$arrays_sha" "$identity_sha" "$keys_sha";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
test -f "$7";test ! -L "$7"
keys="$(realpath -- "$7")"
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
script="$work/jacaranda_v31_growth_ownership_receipt_path_correction.py"
guard="$work/no_network_pure_jac_v31_exec.py"
helper="$base/neutral_factory_ui.py"
prior="$base/cerrado-jacaranda-study/v3-structural-clean-native-source"
master="$prior/cerrado-jacaranda-native-v3-living-junctions.blend"
proof="$prior/neutral-factory-ui-identity-proof.json"
case "$keys" in "$prior/"*) ;; *) exit 2;; esac
pred="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1"
pre="$pred/structural-precompute-receipt.json";arrays="$pred/corrected-native-ring-arrays.npz"
out="$work/jacaranda-v31-offline-emergence-attempt1";log="$out.supervised.log"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$python" "$script" "$guard" "$helper" "$master" "${master%.blend}.author.json" "$keys" "$proof" "$pre" "$arrays";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638' "$script" \
 '323e543297b3ef634b988b9b08e158aa0cd2b8793bb67de35bd93b3f40c970f0' "$guard" \
 '61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d' "$helper" \
 "$master_sha" "$master" "$author_sha" "${master%.blend}.author.json" "$keys_sha" "$keys" "$identity_sha" "$proof" \
 "$pre_sha" "$pre" "$arrays_sha" "$arrays" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no pure Jacaranda V3.1 job launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out";test ! -e "$log";test ! -L "$log"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 trap 'date -u "+Pure Jacaranda V3.1 materialization lane released %FT%TZ"' EXIT
 date -u '+Pure Jacaranda V3.1 materialization acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i \
 PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" \
 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
 "$python" -B "$guard" "$script" "$master" "$helper" "$arrays" "$pre" "$out" "$keys" "$master_sha" "$author_sha" "$pre_sha" "$arrays_sha" "$identity_sha" "$keys_sha"
 } >"$log" 2>&1
 test -s "$out/jacaranda-v31-actual-emergence-receipt.json";test -s "$out/jacaranda-v31-actual-emergence-transform-curves.npz"
 verify
 "$python" -B - "$out" "$master_sha" "$author_sha" "$pre_sha" "$arrays_sha" "$identity_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=p/'jacaranda-v31-actual-emergence-transform-curves.npz'
r=json.loads((p/'jacaranda-v31-actual-emergence-receipt.json').read_text())
with a.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert r['actual_transform_archive_sha256']==d and r['actual_transform_archive_bytes']==a.stat().st_size
assert r['source_script_sha256']=='44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638'
assert [r[x]for x in ('prior_master_sha256','prior_author_sha256','prior_exact_structural_precompute_sha256','prior_exact_corrected_key_archive_sha256','prior_exact_clean_identity_sha256')]==sys.argv[2:]
assert r['prior_hidden_parent_axisframes']==577 and r['species_specific_exact_mature_handoff_frame']==474
assert r['corrected_native_object_transform_axes']==795 and len(r['axis_curves'])==795
assert r['integer_frame_check']['max_native_axis_seat_gap_m']<.001 and not r['integer_frame_check']['unsupported_parent_axes']
assert r['midpoint_frame_check']['max_native_axis_seat_gap_m']<.004 and not r['midpoint_frame_check']['unsupported_parent_axes']
assert r['organ_actors_to_bind_to_actual_wood']==9092 and len(r['organ_parent_and_gate_plan'])==9092
assert r['maximum_pure_organ_world_seat_residual_m']<5.e-5 and r['all_prior_native_shape_keys_retained']==31427 and r['all_mature_integer_transforms_identity']
PY
 sha256sum "$out/jacaranda-v31-actual-emergence-receipt.json" "$out/jacaranda-v31-actual-emergence-transform-curves.npz"
) 9<>"$lock"
