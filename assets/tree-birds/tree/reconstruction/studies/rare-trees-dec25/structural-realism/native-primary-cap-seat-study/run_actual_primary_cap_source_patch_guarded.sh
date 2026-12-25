#!/bin/bash
# One future root-approved pure actual primary branch-seat source job.
# No Blender, no native source writes. Retains partial/failure evidence.
set -euo pipefail
umask 077
test "$#" -eq 1;slug="$1";case "$slug" in silk|jac) ;;*)exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
script="$work/materialize_actual_primary_cap_source_patch.py";guard="$work/no_network_actual_primary_cap_pure_exec.py"
out="$work/$slug-primary-cap-pure-attempt1";proof="$out/actual-primary-cap-readable-source-proof.json";log="$out/supervised-pure.log"
lock=/tmp/anuxeve-native.lock;test -f "$lock" && test ! -L "$lock"
verify(){
 for p in "$python" "$script" "$guard";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '01de345bdfdd4cab0401058df6673511f19a65fc46ebdfc8066c7a2c6c1a2a58' "$script" \
 'be8289f6a1c5bec7a81e8e313f6cf237c0264dbed55b3b80dc69f829bfb2fa64' "$guard" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared lane busy; no additional pure cap computation';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out"
 trap 'date -u "+Primary cap pure lane released %FT%TZ"' EXIT
 date -u '+Primary cap pure lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$script" "$base" "$slug" >"$proof"
 } 2>"$log"
 test -s "$proof";verify
 /usr/bin/python3 -B - "$proof" "$slug" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text());rows=r['actual_all_checked_primary_axes'];slug=sys.argv[2]
assert len(rows)==(7 if slug=='silk'else 8)
assert r['actual_all_mature_and_transition_source_checks_passed']==all(not q['failures']for q in rows)
for q in rows:
 assert q['actual_mature_integer_dates']==390 and q['actual_interstage_integer_dates']==26 and q['all_young_native_keys_and_noncap_vertices_byte_equal']
 if q['failures']:assert 'exact_readable_mature_cap_patch_rows'not in q
 else:assert 'exact_readable_mature_cap_patch_rows'in q
if slug=='silk':assert r['actual_all_mature_and_transition_source_checks_passed']and r['actual_fully_passed_patch_axis_count']==5
print('ACTUAL SOURCE PRIMARY CAP RESULTS: fully passed',r['actual_all_mature_and_transition_source_checks_passed'],'eligible changed axes',r['actual_fully_passed_patch_axis_count'],'failed axes',r['actual_failed_axis_count'])
PY
 sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
