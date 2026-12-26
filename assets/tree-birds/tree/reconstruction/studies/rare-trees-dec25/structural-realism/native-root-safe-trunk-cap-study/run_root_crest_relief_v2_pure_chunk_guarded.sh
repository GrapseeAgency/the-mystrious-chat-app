#!/bin/bash
# One separate root-reviewed pure actual root crest integer source slice.
# No native Blender, no automatic chaining, no original file writes.
set -euo pipefail
umask 077
test "$#" -eq 3;slug="$1";s="$2";e="$3"
case "$slug" in
 jac)prefix=jacaranda-v33;F=4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c;Q=24788899bf6a483c476ac22b75d58f5acbc40b8848f390545a421c033c155ab0;P=e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12;N=325393;;
 silk)prefix=persian-v42;F=36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666;Q=c8d4ff9e0cfcf6cbd388c88487594f7694de3a422cc207ff881a2bf7219c9853;P=24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc;N=142196;;
 *)exit 64;;
esac
case "$s:$e" in 221:283|284:346|347:409|410:472|473:535|536:598|599:661|662:724|725:787|788:840) ;;*)exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/plan_verify_actual_root_crest_relief_v2.py";guard="$work/no_network_root_crest_relief_v2_pure_exec.py";kernel="$work/actual_root_crest_relief_focal_candidate.py"
foot="$work/$prefix-root-safe-trunk-cap-readable-patch.json";focal="$work/actual-root-crest-relief-focal-attempt1/$slug-root-crest-relief-focal.json"
plan="$work/root-crest-readable-plan-and-focal-attempt1/$slug-readable-root-crest-plan.json"
out="$work/root-crest-v2-$slug-integer-$s-$e-attempt1";proof="$out/actual-source-proof.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$python" "$src" "$guard" "$kernel" "$foot" "$focal" "$plan";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 'f81e35943e8b5ea48c8a3f4dd848ceede235324040425160db70deef3d467fde' "$src" \
 '21fda3624d8930a42e1336c9c5b1c2964f96af973a76b1e2426dc3ae5882f6e6' "$guard" \
 'b43028c0bd87759626a0ea87ff7823e6dac46e0c18eb40a1b49d51cd18b7f897' "$kernel" \
 "$F" "$foot" "$Q" "$focal" "$P" "$plan" |sha256sum --strict -c -
 test "$(wc -c <"$plan")" -eq "$N"
}
(
 flock -n 9 || { echo 'Shared lane busy; no root crest pure source work launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out"
 trap 'date -u "+Root crest pure lane released %FT%TZ"' EXIT
 date -u '+Root crest pure lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$slug" chunk "$plan" "$P" "$s" "$e" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof";sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 /usr/bin/python3 -B - "$proof" "$P" "$s" "$e" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);r=json.loads(p.read_text());lo,hi=map(int,sys.argv[3:])
assert r['source_root_plan_sha256']==sys.argv[2]and r['actual_source_integer_range']==[lo,hi]and r['actual_source_integer_frames']==hi-lo+1
assert r['actual_original_first_three_lower_XY_distal_root_and_source_terrain_unchanged']and [q['frame']for q in r['actual_source_integer_witnesses']]==list(range(lo,hi+1))
assert r['actual_failure_count']==len(r['actual_failure_rows'])
print('Actual root crest source integers',lo,hi,'passed',r['actual_all_integer_root_crest_source_checks_passed'],'failures',r['actual_failure_count'])
if not r['actual_all_integer_root_crest_source_checks_passed']:raise SystemExit(17)
PY
) 9<>"$lock"
