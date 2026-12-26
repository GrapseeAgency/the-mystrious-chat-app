#!/bin/bash
# One root-approved pure donor internal collision proof of all five actual
# existing adult leaf donors for one species. Source parse once; exact
# prior candidate root receipts, no Blender or source/native write.
set -euo pipefail
umask 077
test "$#" -eq 1;slug="$1"
case "$slug" in jac)P=d85ed5fafe56c34bfa23d1854f4414ec8cd330ca8ef8e7e6e725151ee052c7df;;silk)P=ff3053915bf8321f041b0faec70c125d88f453cf61fb8f19980b89d86184f0cc;;*)exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/verify_actual_leaf_pinna_all_donor_internal_contacts_batch_v3.py";guard="$work/no_network_leaf_pinna_all_donor_batch_v3_exec.py"
plan="$work/actual-native-leaf-pinna-selective-seat-v3-attempt2/$slug-actual-leaf-pinna-seat-candidate.json"
out="$work/leaf-pinna-all-donor-internal-contact-v3-$slug-attempt1";proof="$out/actual-source-contact-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$python" "$src" "$guard" "$plan";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '3d88d30494845797a9812d1ada4abc9bc5895c3e8b41dd1578fea620fb35bb05' "$src" \
 '3549fbbcfd5a3722cac2a44c9e32876eebb4e70c36cf8e3efec7cd4bf0f1d7a0' "$guard" "$P" "$plan" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared lane busy; no shared donor contact proof';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304;test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m700 "$out";trap 'date -u "+Leaf pinna donor source proof lane released %FT%TZ"' EXIT
 date -u '+Leaf pinna donor source proof lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$slug" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof";sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 /usr/bin/python3 -B - "$proof" "$slug" "$P" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);s=sys.argv[2];r=json.loads(p.read_text());a=r['actual_source_donor_full_contact_results']
assert r['actual_species_slug']==s and r['exact_candidate_source_plan_sha256']==sys.argv[3] and r['actual_native_adult_donor_count']==len(a)==5
assert [x['actual_native_leaf_donor']for x in a]==['Native twice-divided compound leaf • %02d'%k for k in range(2,7)]
assert all(x['exact_candidate_source_plan_sha256']==sys.argv[3]and x['actual_shape_contact_mode']=='full' for x in a)
assert all([w['actual_source_shape_key_weight']for w in x['actual_shape_key_weight_contact_rows']]==([0.]if s=='jac'else[0.,.35,.70,.82,1.])for x in a)
assert r['actual_total_failure_count']==sum(x['actual_failure_count']for x in a)
print('Actual five-donor source contact proof:',s,'passed',r['actual_all_donor_source_contact_gates_passed'],'failures',r['actual_total_failure_count'])
if not r['actual_all_donor_source_contact_gates_passed']:raise SystemExit(17)
PY
) 9<>"$lock"
