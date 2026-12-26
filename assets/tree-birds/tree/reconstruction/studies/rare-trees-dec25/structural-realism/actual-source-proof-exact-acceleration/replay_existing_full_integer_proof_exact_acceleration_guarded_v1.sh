#!/bin/bash
# Root-only one exact accelerator equivalence replay AGAINST an actual
# accepted original pure receipt. Same dates, existing guards, no new
# central proof or art, no Blender or automatically chained jobs.
set -euo pipefail
umask 077
test "$#" -eq 5;variant="$1";slug="$2";s="$3";e="$4";R="$5"
[[ "$R" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
case "$variant" in
 upper)
  folder="$base/structural-realism/native-upper-cambium-source-study"
  orig="$folder/plan_verify_actual_upper_cambium_stagger_v5.py";O=58ca2ce99c75fec7b8d6202f029f73c0f61e5b8442cb8d657176f5e249e1c5c6
  baseline="$folder/stagger-v5-$slug-integer-$s-$e-attempt1/actual-source-proof.json";plan="$folder/stagger-v5-source-plan-and-focal-attempt1/$slug-readable-source-plan.json"
  case "$s:$e" in 339:401|402:464|465:527|528:590|591:653|654:716|717:779|780:840);;*)exit 64;;esac
  case "$slug" in jac)P=e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938;;silk)P=299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144;;*)exit 64;;esac;;
 root)
  folder="$base/structural-realism/native-root-safe-trunk-cap-study"
  orig="$folder/plan_verify_actual_root_crest_relief_v2.py";O=f81e35943e8b5ea48c8a3f4dd848ceede235324040425160db70deef3d467fde
  baseline="$folder/root-crest-v2-$slug-integer-$s-$e-attempt1/actual-source-proof.json";plan="$folder/root-crest-readable-plan-and-focal-attempt1/$slug-readable-root-crest-plan.json"
  case "$s:$e" in 221:283|284:346|347:409|410:472|473:535|536:598|599:661|662:724|725:787|788:840);;*)exit 64;;esac
  case "$slug" in jac)P=e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12;;silk)P=24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc;;*)exit 64;;esac;;
 *)exit 64;;
esac
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/execute_original_proof_exact_accelerated_v1.py";guard="$work/no_network_exact_proof_accelerated_replay_v1_exec.py";acc="$work/exact_source_proof_acceleration_v1.py"
out="$work/replay-$variant-$slug-$s-$e-attempt1";proof="$out/actual-source-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for f in "$python" "$src" "$guard" "$acc" "$orig" "$plan" "$baseline";do test -f "$f";test ! -L "$f";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '89c833e02c39efa3764818f2d5919712041d91179a94fff731bf68d9c7db22ac' "$src" \
 '519de05941c49b16f2603fc1e949f40970811faa17baa9a247d8e5d28f550525' "$guard" \
 '605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77' "$acc" \
 "$O" "$orig" "$P" "$plan" "$R" "$baseline" |sha256sum --strict -c -
 /usr/bin/python3 -B - "$baseline" "$variant" "$P" "$s" "$e" <<'PY'
from pathlib import Path
import json,sys
q=json.loads(Path(sys.argv[1]).read_text());root=sys.argv[2]=='root';s,e=map(int,sys.argv[4:])
assert q['source_root_plan_sha256'if root else'source_plan_sha256']==sys.argv[3]
assert q['actual_source_integer_range']==[s,e]and q['actual_source_integer_frames']==e-s+1 and [x['frame']for x in q['actual_source_integer_witnesses']]==list(range(s,e+1))
assert q['actual_failure_count']==0 and q['actual_failure_rows']==[]and q['actual_all_integer_root_crest_source_checks_passed'if root else'actual_all_integer_source_checks_passed']
PY
}
(
 flock -n 9 || { echo 'Shared lane busy; no exact acceleration replay launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m700 "$out"
 trap 'date -u "+Exact acceleration replay lane released %FT%TZ"' EXIT
 date -u '+Exact acceleration replay lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$variant" "$slug" "$s" "$e" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof"
 sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 # Only actual byte-equivalence is PASS. Independent output stays
 # separate and a differing result cannot create a central source proof.
 cmp -s "$baseline" "$proof" || { echo 'EXACT ORIGINAL RECEIPT BYTE COMPARISON FAILED';exit 17; }
 /usr/bin/python3 -B - "$out/exact-byte-equivalence-receipt.json" "$variant" "$slug" "$s" "$e" "$R" "$O" "$P" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);v,s,a,b,R,O,P=sys.argv[2:]
q=dict(scope='Actual exact original full source proof reproduced under isolated performance substitutions. Original and replay receipt bytes independently compared; this is not a new native or art result.',variant=v,species_slug=s,source_frames_inclusive=[int(a),int(b)],original_proof_sha256=R,accelerated_proof_sha256=R,exact_original_source_sha256=O,exact_source_plan_sha256=P,accelerator_sha256='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77',accelerator_executor_sha256='89c833e02c39efa3764818f2d5919712041d91179a94fff731bf68d9c7db22ac',actual_independent_full_original_receipt_bytes_exact=True)
with p.open('x',encoding='utf-8')as f:f.write(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
PY
 sha256sum "$out/exact-byte-equivalence-receipt.json"
) 9<>"$lock"
