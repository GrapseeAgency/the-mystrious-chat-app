#!/bin/bash
# Root-only optional one pure whole-date slice AFTER actual full receipt
# equivalence of this same original proof variant. Two actual archive
# species differentials are required; reference may be either species
# for same unchanged proof variant. No original overwrite, no native.
set -euo pipefail
umask 077
test "$#" -eq 8;variant="$1";slug="$2";s="$3";e="$4";refslug="$5";rs="$6";re="$7";E="$8"
[[ "$E" =~ ^[0-9a-f]{64}$ ]]
case "$refslug" in jac|silk);;*)exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
range_ok(){
 case "$variant" in
 upper)case "$1:$2" in 339:401|402:464|465:527|528:590|591:653|654:716|717:779|780:840);;*)exit 64;;esac;;
 root)case "$1:$2" in 221:283|284:346|347:409|410:472|473:535|536:598|599:661|662:724|725:787|788:840);;*)exit 64;;esac;;
 *)exit 64;;
 esac
}
range_ok "$s" "$e";range_ok "$rs" "$re"
case "$variant" in
 upper)
 folder="$base/structural-realism/native-upper-cambium-source-study";orig="$folder/plan_verify_actual_upper_cambium_stagger_v5.py";O=58ca2ce99c75fec7b8d6202f029f73c0f61e5b8442cb8d657176f5e249e1c5c6
 out="$folder/stagger-v5-$slug-integer-$s-$e-attempt1";refbase="$folder/stagger-v5-$refslug-integer-$rs-$re-attempt1/actual-source-proof.json";plan="$folder/stagger-v5-source-plan-and-focal-attempt1/$slug-readable-source-plan.json"
 case "$slug" in jac)P=e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938;;silk)P=299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144;;*)exit 64;;esac
 case "$refslug" in jac)RP=e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938;;silk)RP=299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144;;esac;;
 root)
 folder="$base/structural-realism/native-root-safe-trunk-cap-study";orig="$folder/plan_verify_actual_root_crest_relief_v2.py";O=f81e35943e8b5ea48c8a3f4dd848ceede235324040425160db70deef3d467fde
 out="$folder/root-crest-v2-$slug-integer-$s-$e-attempt1";refbase="$folder/root-crest-v2-$refslug-integer-$rs-$re-attempt1/actual-source-proof.json";plan="$folder/root-crest-readable-plan-and-focal-attempt1/$slug-readable-root-crest-plan.json"
 case "$slug" in jac)P=e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12;;silk)P=24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc;;*)exit 64;;esac
 case "$refslug" in jac)RP=e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12;;silk)RP=24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc;;esac;;
 *)exit 64;;
esac
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/execute_original_proof_exact_accelerated_v1.py";guard="$work/no_network_exact_proof_accelerated_replay_v1_exec.py";acc="$work/exact_source_proof_acceleration_v1.py"
ref="$work/replay-$variant-$refslug-$rs-$re-attempt1";eq="$ref/exact-byte-equivalence-receipt.json";refproof="$ref/actual-source-proof.json"
dj="$work/actual-archive-differential-v1-attempt1/jac-actual-archive-differential.json";ds="$work/actual-archive-differential-v1-attempt1/silk-actual-archive-differential.json";proof="$out/actual-source-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for f in "$python" "$src" "$guard" "$acc" "$orig" "$plan" "$refbase" "$refproof" "$eq" "$dj" "$ds";do test -f "$f";test ! -L "$f";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '89c833e02c39efa3764818f2d5919712041d91179a94fff731bf68d9c7db22ac' "$src" \
 '519de05941c49b16f2603fc1e949f40970811faa17baa9a247d8e5d28f550525' "$guard" \
 '605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77' "$acc" \
 'c1b5661d8f963a17d51b68bf9ace25340792124946e8234d8080210ae774e0fb' "$dj" \
 '46eb530b32d86177511fff0d5f390bbd408195f6616645a70397f5068f95f4f0' "$ds" \
 "$O" "$orig" "$P" "$plan" "$E" "$eq" |sha256sum --strict -c -
 cmp -s "$refbase" "$refproof"
 /usr/bin/python3 -B - "$eq" "$refbase" "$refproof" "$variant" "$refslug" "$rs" "$re" "$O" "$RP" <<'PY'
from pathlib import Path
import json,hashlib,sys
eq,b,r=map(Path,sys.argv[1:4]);v,s,a,z,O,P=sys.argv[4:]
def h(x):
 with x.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
q=json.loads(eq.read_text());old=json.loads(b.read_text());root=v=='root'
assert q['variant']==v and q['species_slug']==s and q['source_frames_inclusive']==[int(a),int(z)]and q['exact_original_source_sha256']==O and q['exact_source_plan_sha256']==P
assert q['original_proof_sha256']==q['accelerated_proof_sha256']==h(b)==h(r) and q['actual_independent_full_original_receipt_bytes_exact']
assert q['accelerator_sha256']=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'and q['accelerator_executor_sha256']=='89c833e02c39efa3764818f2d5919712041d91179a94fff731bf68d9c7db22ac'
assert old['source_root_plan_sha256'if root else'source_plan_sha256']==P and old['actual_failure_count']==0 and old['actual_all_integer_root_crest_source_checks_passed'if root else'actual_all_integer_source_checks_passed']
PY
}
(
 flock -n 9 || { echo 'Shared lane busy; no accepted exact acceleration work launched';exit 75; }
 test -w "$folder";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$folder"|tail -1)" -ge 805306368
 verify
 mkdir -m700 "$out"
 trap 'date -u "+Exact accepted accelerated pure lane released %FT%TZ"' EXIT
 date -u '+Exact accepted accelerated pure lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$variant" "$slug" "$s" "$e" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof"
 sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 /usr/bin/python3 -B - "$proof" "$variant" "$slug" "$P" "$s" "$e" "$E" "$O" "$refslug" "$rs" "$re" <<'PY'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);v,slug,P,s,e,E,O,rs,ra,rb=sys.argv[2:];s,e=int(s),int(e)
root=v=='root';q=json.loads(p.read_text())
assert q['source_root_plan_sha256'if root else'source_plan_sha256']==P and q['actual_source_integer_range']==[s,e]and q['actual_source_integer_frames']==e-s+1
assert q['actual_original_first_three_lower_XY_distal_root_and_source_terrain_unchanged'if root else'actual_parent_and_root_and_real_owner_brackets_verified']and [x['frame']for x in q['actual_source_integer_witnesses']]==list(range(s,e+1))
assert q['actual_failure_count']==len(q['actual_failure_rows'])
with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
passed=q['actual_all_integer_root_crest_source_checks_passed'if root else'actual_all_integer_source_checks_passed']
out=dict(scope='Actual full integer pure source proof via prior verified receipt-exact acceleration. All original source proof logic and receipt format unchanged; source evidence only, no native or visual acceptance.',variant=v,species_slug=slug,actual_source_integer_range=[s,e],actual_proof_sha256=h,exact_source_plan_sha256=P,exact_original_proof_script_sha256=O,accelerator_full_reference_equivalence_receipt_sha256=E,actual_reference_species_slug=rs,actual_reference_frames=[int(ra),int(rb)],actual_proof_passed=bool(passed),actual_failure_count=q['actual_failure_count'])
with (p.parent/'exact-acceleration-input-gate.json').open('x',encoding='utf-8')as f:f.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
if not passed:raise SystemExit(17)
PY
 sha256sum "$out/exact-acceleration-input-gate.json"
) 9<>"$lock"
