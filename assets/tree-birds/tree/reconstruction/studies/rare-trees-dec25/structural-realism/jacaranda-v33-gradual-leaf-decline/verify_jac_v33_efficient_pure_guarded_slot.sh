#!/bin/bash
# Future exact V3.3 efficient post-author pure source proof only.
set -euo pipefail
umask 077
test "$#" -eq 2
M="$1";A="$2";[[ "$M" =~ ^[0-9a-f]{64}$ && "$A" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
source="$work/verify_jac_v33_efficient_pure_native_trajectory.py";guard="$work/no_network_jac_v33_efficient_pure_exec.py"
native="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-author-attempt2"
master="$native/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend";author="${master%.blend}.author.json"
out="$native/independent-pure-native-trajectory-attempt1";temp="$out/unverified-pure-output.json";receipt="$out/actual-native-v33-trajectory-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$python" "$source" "$guard" "$master" "$author";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 'cd6b62352f0f3b13bee161bc84aa5edf96b9eeed91cee4efff89a28cab4ecc72' "$source" \
 '497f4521a83955d18d1777c810dc3c9f69827ea752e299afceebf55d2f15c304' "$guard" \
 "$M" "$master" "$A" "$author" |sha256sum --strict -c -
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
