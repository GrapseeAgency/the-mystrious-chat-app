#!/bin/bash
# One distinct root-reviewed pure candidate plan or 63-frame source proof
# chunk. No native Blender, no source edit, no automatic chunk chain.
set -euo pipefail
umask 077
test "$#" -eq 4
slug="$1";mode="$2";test "$mode" = chunk
case "$slug" in
 jac)prefix=jacaranda-v33;G=c4793862a452ecdad252c52944fb05b4e42fcc30a76c26adfe5a578c34b5f318;Q=7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7;P=e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938;N=649291;;
 silk)prefix=persian-v42;G=91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187;Q=9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b;P=299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144;N=395670;;
 *)exit 64;;
esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
src="$work/plan_verify_actual_upper_cambium_stagger_v5.py";guard="$work/no_network_upper_cambium_stagger_v5_pure_exec.py"
geometry="$work/upper_cambial_staggered_growth_kernel_v5.py";collision="$work/native_changed_triangle_collision_kernel.py"
gate="$work/$prefix-actual-trunk-organ-gate-census.json";top="$work/$prefix-actual-all-wood-topology.json"
plan_dir="$work/stagger-v5-source-plan-and-focal-attempt1";plan="$plan_dir/$slug-readable-source-plan.json";extra=()
case "$mode" in
 plan)test "$#" -eq 2;out="$plan_dir";proof="$plan";;
 chunk)test "$#" -eq 4;s="$3";e="$4"
  case "$s:$e" in 339:401|402:464|465:527|528:590|591:653|654:716|717:779|780:840) ;;*)exit 64;;esac
  out="$work/stagger-v5-$slug-integer-${s}-${e}-attempt1";proof="$out/actual-source-proof.json";extra=("$plan" "$P" "$s" "$e");;
 *)exit 64;;
esac
lock=/tmp/anuxeve-native.lock;test -f "$lock" && test ! -L "$lock"
verify(){
 for p in "$python" "$src" "$guard" "$geometry" "$collision" "$gate" "$top";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '58ca2ce99c75fec7b8d6202f029f73c0f61e5b8442cb8d657176f5e249e1c5c6' "$src" \
 '694ef1f70e12d8b601e0aa7bfd0293f4d4b6961468b07aa6272efc0015992462' "$guard" \
 '0802ff7c0916c5488b27fc84409db7db10904c7501603af8167abbe7b993830e' "$geometry" \
 '17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8' "$collision" \
 "$G" "$gate" "$Q" "$top" |sha256sum --strict -c -
 if [ "$mode" = chunk ];then test -f "$plan";test ! -L "$plan";printf '%s  %s\n' "$P" "$plan"|sha256sum --strict -c -;fi
}
(
 flock -n 9 || { echo 'Shared lane busy; no upper cambial pure source work launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out"
 trap 'date -u "+Upper cambial pure lane released %FT%TZ"' EXIT
 date -u '+Upper cambial pure lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 540s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "$python" -B "$guard" "$src" "$base" "$slug" "$mode" "${extra[@]}" >"$proof"
 } 2>"$out/supervised-pure.log"
 verify;test -s "$proof"
 sha256sum "$proof" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
 if [ "$mode" = plan ];then test "$(wc -c <"$proof")" -eq "$N";printf '%s  %s\n' "$P" "$proof"|sha256sum --strict -c -;fi
 if [ "$mode" = chunk ];then
  /usr/bin/python3 -B - "$proof" "$P" "$s" "$e" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);r=json.loads(p.read_text());lo,hi=map(int,sys.argv[3:])
assert r['source_plan_sha256']==sys.argv[2]and r['actual_source_integer_range']==[lo,hi]and r['actual_source_integer_frames']==hi-lo+1
assert r['actual_parent_and_root_and_real_owner_brackets_verified']and [q['frame']for q in r['actual_source_integer_witnesses']]==list(range(lo,hi+1))
assert r['actual_failure_count']==len(r['actual_failure_rows'])
print('Actual pure integer result:',lo,hi,'passed',r['actual_all_integer_source_checks_passed'],'failure count',r['actual_failure_count'])
if not r['actual_all_integer_source_checks_passed']:raise SystemExit(17)
PY
 fi
) 9<>"$lock"
