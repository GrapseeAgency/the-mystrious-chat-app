#!/bin/bash
# One root-approved, exact existing-source pure early primary physical gate.
# Dates are integer ticks at twice the original Blender source frame.
# No native Blender, no source edits, no automatic multi-slice chaining.
set -euo pipefail
umask 077
test "$#" -eq 3;slug="$1";s="$2";e="$3"
case "$slug" in
 jac)P=7d5965a93e228790a9f39576d83d7a7615d1469126a5603e027b9cccf377b1c4;case "$s:$e" in 437:461|462:486|487:511|512:519);;*)exit 64;;esac;;
 silk)P=d0a6aecfa4eaf4adf7a0dd9ba3e71f2f8cba20c576b3c525ecc52087cbe0a127;case "$s:$e" in 453:477|478:502|503:515);;*)exit 64;;esac;;
 *)exit 64;;
esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/verify_actual_primary_velocity_physical_support_v2.py";guard="$work/no_network_primary_velocity_physical_support_v2_exec.py"
plan="$work/actual-source-velocity-probe-v2-attempt1/$slug-actual-primary-arc-velocity-source-probe.json"
out="$work/primary-velocity-physical-v2-$slug-ticks2-$s-$e-attempt1";proof="$out/actual-source-physical-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$python" "$src" "$guard" "$plan";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 'ef4ca682c393d3f2ade52541f4a053b3a2b4f0a44b8a255ced5c5334adde1a0b' "$src" \
 '48247c6cdd6ba0b81ff24f0a5ecb311720fb408daa721d58ba0cff40aecad70d' "$guard" \
 "$P" "$plan" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared lane busy; no early primary source proof launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m700 "$out"
 trap 'date -u "+Early primary physical source lane released %FT%TZ"' EXIT
 date -u '+Early primary physical source lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$slug" "$s" "$e" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof"
 sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 /usr/bin/python3 -B - "$proof" "$P" "$s" "$e" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);r=json.loads(p.read_text());a,b=map(int,sys.argv[3:])
assert r['exact_candidate_velocity_plan_sha256']==sys.argv[2] and r['actual_source_tick_twice_range']==[a,b]and r['actual_source_half_integer_samples']==b-a+1
assert [x['native_source_tick_twice']for x in r['actual_source_witness_rows']]==list(range(a,b+1))
assert r['actual_all_source_dates_after_branch_handoff_and_old_shape_keys_unchanged'] and r['actual_no_true_child_or_organ_owner_active_during_changes']and r['actual_failure_count']==len(r['actual_failure_rows'])
print('Actual early primary physical source ticks2:',a,b,'passed',r['actual_full_slice_physical_support_passed'],'failures',r['actual_failure_count'])
if not r['actual_full_slice_physical_support_passed']:raise SystemExit(17)
PY
) 9<>"$lock"
