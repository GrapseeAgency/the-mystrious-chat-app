#!/bin/bash
# One separate root-approved actual distal source full integer slice.
# Existing V2 focal/merge contact receipts pinned, no Blender, no source
# edit, no automatic chaining, existing lower/upper native lineage kept.
set -euo pipefail
umask 077
test "$#" -eq 3;slug="$1";s="$2";e="$3"
case "$slug" in
 jac)P=7d5cbcee7205911fe82daa5a6521be316fc98ec02655eab1444cf8be4340ece6;F=5dca62c501c876e30492fe00e92dab83d7ec02751900d9c8a80b0676a3385ca0;M=2c5ebdb486a7b38f2c440dc0d93876a8e1b78f751f5a2a6b14771ab9354d73c0;case "$s:$e" in 426:488|489:551|552:614|615:677|678:740|741:803|804:840);;*)exit 64;;esac;;
 silk)P=dc70dc6fd577ecee7871db48d11f27533e328e23cf79d8e97757a431b60b90b5;F=f07693bef4cca41ed77cd41cd7c15179f363da0d937799b7f3cedd40d841e1d5;M=e46796e3f68d6ef2d197fa645bb155ac73e82cb888c5eefe1f68b794c8b6ab62;case "$s:$e" in 381:443|444:506|507:569|570:632|633:695|696:758|759:821|822:840);;*)exit 64;;esac;;
 *)exit 64;;
esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/verify_actual_terminal_distal_wood_full_integer_contacts_v2.py";guard="$work/no_network_distal_terminal_full_contacts_v2_exec.py"
plan="$work/actual-terminal-distal-wood-support-candidate-v2-attempt1/$slug-actual-distal-wood-source-candidate.json"
focal="$work/actual-terminal-distal-focal-contacts-v2-attempt1/$slug-actual-focal-contacts.json";merge="$work/actual-distal-root-upper-merge-source-attempt1/$slug-actual-merge-separation.json"
out="$work/actual-distal-v2-$slug-integer-$s-$e-attempt1";proof="$out/actual-source-physical-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$python" "$src" "$guard" "$plan" "$focal" "$merge";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '6811542b9cb8813d439da374924095db2e722d3c513f1640e47f5f4575066e4d' "$src" \
 '66b5eab41bdee6112ad0ff170cd234eabe3580dd4664ca1cc5e449339c9a5c14' "$guard" \
 "$P" "$plan" "$F" "$focal" "$M" "$merge" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared lane busy; no distal terminal pure source job launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304;test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m700 "$out"
 trap 'date -u "+Distal source pure lane released %FT%TZ"' EXIT
 date -u '+Distal source pure lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$slug" "$s" "$e" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof"
 sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 /usr/bin/python3 -B - "$proof" "$P" "$F" "$M" "$s" "$e" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);q=json.loads(p.read_text());s,e=map(int,sys.argv[5:])
assert [q[k]for k in ('actual_source_candidate_plan_sha256','actual_previous_focal_contact_proof_sha256','actual_previous_complete_merge_separation_proof_sha256')]==sys.argv[2:5]
assert q['actual_source_integer_range']==[s,e]and q['actual_source_integer_frames']==e-s+1 and [x['frame']for x in q['actual_source_integer_witness_rows']]==list(range(s,e+1))
assert q['actual_failure_count']==len(q['actual_failure_rows'])
print('Actual distal source integer region:',s,e,'passed',q['actual_integer_distal_physical_contacts_passed'],'failures',q['actual_failure_count'])
if not q['actual_integer_distal_physical_contacts_passed']:raise SystemExit(17)
PY
) 9<>"$lock"
