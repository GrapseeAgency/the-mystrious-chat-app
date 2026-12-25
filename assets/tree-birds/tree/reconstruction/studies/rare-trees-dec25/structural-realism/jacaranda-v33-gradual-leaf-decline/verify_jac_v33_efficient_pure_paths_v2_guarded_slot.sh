#!/bin/bash
# Separate exact V3.3 efficient post-author pure source proof path-binding correction only.
set -euo pipefail
umask 077
test "$#" -eq 2
M="$1";A="$2";[[ "$M" =~ ^[0-9a-f]{64}$ && "$A" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
source="$work/verify_jac_v33_efficient_pure_native_trajectory_paths_v2.py";guard="$work/no_network_jac_v33_efficient_pure_paths_v2_exec.py"
native="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-author-attempt2"
master="$native/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend";author="${master%.blend}.author.json"
failed="$native/independent-pure-native-trajectory-attempt1"
failed_log="$failed/supervised-pure.log";failed_output="$failed/unverified-pure-output.json"
out="$native/independent-pure-native-trajectory-attempt2";temp="$out/unverified-pure-output.json";receipt="$out/actual-native-v33-trajectory-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$python" "$source" "$guard" "$master" "$author" "$failed_log" "$failed_output";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '7d4b1b92d2706c8f18de639711982346881d353e8fa582d46468e23d9c563a7d' "$source" \
 'b86bf0efa3991d4412074af80517b98c31b12a4158f0ed744f05e90454c8ae3a' "$guard" \
 "$M" "$master" "$A" "$author" \
 '4794942f0581d87a257965fe0ead02c9f5269b84d4d676c1eae0ee9e9dd42480' "$failed_log" \
 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855' "$failed_output" |sha256sum --strict -c -
 test "$(stat -c %s "$failed_log")" -eq 938
 test "$(stat -c %s "$failed_output")" -eq 0
 test ! -e "$failed/actual-native-v33-trajectory-proof.json"
}
(
 flock -n 9 || { echo 'Shared native lane busy; no pure V3.3 post-author proof launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out"
 trap 'date -u "+Jac V3.3 efficient pure readback lane released %FT%TZ"' EXIT
 date -u '+Jac V3.3 efficient pure readback lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" \
 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
 "$python" -B "$guard" "$source" "$base" "$M" "$A" >"$temp"
 } 2>"$out/supervised-pure.log"
 test -s "$temp";verify
 /usr/bin/python3 -B - "$temp" "$M" "$A" <<'PY'
import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text());assert r['actual_native_v33_master_sha256']==sys.argv[2] and r['actual_native_v33_author_sha256']==sys.argv[3]
assert r['actual_native_v32_master_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['actual_exact_all_6128_written_leaf_scale_rotation_and_gate_arrays']==6128 and r['actual_unchanged_outside_original_scale_rotation_knots']==281888
assert r['actual_new_sparse_source_dates']==179297 and r['actual_changed_visibility_actor_pairs']==5033
assert r['actual_original_wood_key_count']==31427 and r['actual_original_owner_wood_flower_and_fruit_records_unchanged']
assert r['actual_all_original_organ_mesh_donors_unchanged'] and r['actual_all_leaf_other_actions_and_owner_bindings_unchanged']
assert r['actual_parent_aware_forecast_all_selected_source_dates_exact'] and r['actual_outside_window_source_owner_aggregate_and_counts_unchanged']
PY
 # Preserve partial evidence on failure; only after semantic success create
 # the actual proof as a separate exact source JSON local file.
 test ! -e "$receipt";(set -o noclobber;cat "$temp" >"$receipt")
 cmp -s "$temp" "$receipt";sha256sum "$receipt"
) 9<>"$lock"
