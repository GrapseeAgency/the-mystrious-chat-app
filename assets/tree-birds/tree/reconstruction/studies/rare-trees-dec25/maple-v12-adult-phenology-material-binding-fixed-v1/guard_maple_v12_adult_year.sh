#!/usr/bin/env bash
# Root-coordinated one-native-scope at a time. Previous exact V11 and
# all source inputs immutable. Same original stock / autoexec-disabled /
# no-network / 7GiB / two-thread / 120s author and 75s verifier caps.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/maple-v12-adult-phenology-material-binding-fixed-v1";g="$base/no_network_native_exec.py";manifest="$here/NATIVE_INPUTS.sha256";msha=dacac8b20e4c2b3f344f08b706403efc892e5196f5517be8203295c548c1a52f
root="$base/japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed";out="$root/Japanese-Maple-Adult-Year-V12.blend";auth="$root/author-proof.json";old="$base/japanese-maple/native-author-guarded-structural-v11/Japanese-Maple-Structural-V11.blend"
[ -n "${RARE_NATIVE_SLOT:-}" ]||exit 29
[ "$#" -ge 1 ]||exit 30
mode="$1";shift
[ "$(sha256sum "$manifest"|cut -d' ' -f1)" = "$msha" ]||exit 30
cd "$base"
while read -r h p;do test "${#h}" = 64 && test -f "$p" && test ! -L "$p";done <"$manifest"
sha256sum --strict -c "$manifest"
python3 -B - "$here" <<'PY'
import ast,symtable,builtins,sys
from pathlib import Path
for n in ('maple_v12_phenology_source.py','maple_v12_native_author.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def check(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[check(q)for q in t.get_children()]
 check(t)
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
validsha(){ [[ "$1" =~ ^[a-f0-9]{64}$ ]]; }
if [ "$mode" = author ];then
 [ "$#" = 0 ]||exit 30;scope=author;source="$old";lim=120s;w="$root";args=(author)
else
 [ "$#" -ge 2 ]||exit 30;native="$1";author="$2";shift 2;validsha "$native"&&validsha "$author"||exit 30
 [ -f "$out" ]&&[ ! -L "$out" ]&&[ -f "$auth" ]&&[ ! -L "$auth" ]||exit 30
 printf '%s  %s\n' "$native" "$out" "$author" "$auth"|sha256sum --strict -c -
 source="$out";lim=75s
 if [ "$mode" = verify-source ];then
  [ "$#" = 0 ]||exit 30;scope=verify-source;w="$root/$scope";args=(verify-source "$w/proof.json")
 else
  [ "$#" -ge 1 ]||exit 30;stock="$1";shift;validsha "$stock"||exit 30
  sreceipt="$root/verify-source/proof.json";test -f "$sreceipt"&&test ! -L "$sreceipt";printf '%s  %s\n' "$stock" "$sreceipt"|sha256sum --strict -c -
  python3 -B - "$sreceipt" "$native" "$author" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['scope']=='verify-source'and q['independent_reopen']and q['actual_original_and_new_source_full_static_ledger_valid']and q['native_sha256']==sys.argv[2]and q['exact_author_sha256']==sys.argv[3]
PY
  case "$mode:$*" in
   'verify-year:43 484 720'|'verify-year:721 750 770'|'verify-year:810 845 880'|'verify-year:930 970 1085') scope="verify-year-$1-$3";;
   'verify-flight:937 943'|'verify-flight:944 950'|'verify-flight:951 957'|'verify-flight:958 963') scope="verify-flight-$1-$2";;
   *) exit 30;;
  esac
  w="$root/$scope";args=("$mode" "$w/proof.json" "$@")
 fi
fi
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 test ! -e "$w"&&test ! -L "$w";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u '+V12 adult year exact one native scope %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$source" --threads 2 --python-exit-code 17 -P "$here/maple_v12_native_author.py" -- "${args[@]}" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 if [ "$mode" = author ];then
  test -s "$out"&&test -s "$auth"
  python3 -B - "$out" "$auth" <<'PY'
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);q=json.load(open(sys.argv[2]));assert q['native_bytes']==p.stat().st_size
with p.open('rb')as f:assert q['native_sha256']==hashlib.file_digest(f,'sha256').hexdigest()
assert len(q['detached_wing_actors'])==398 and q['actual_spring_flower_count']==584 and q['actual_paired_fertile_samara_count']==199
PY
  sha256sum "$out" "$auth" >"$w/EXACT_OUTPUTS.sha256"
 else
  test -s "$w/proof.json"
  python3 -B - "$w/proof.json" "$mode" "$native" "$author" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['scope']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['exact_author_sha256']==sys.argv[4]and q['independent_reopen']and q['actual_original_and_new_source_full_static_ledger_valid']
PY
  printf '%s  %s\n' "$native" "$out" "$author" "$auth"|sha256sum --strict -c -
  sha256sum "$w/proof.json" >"$w/EXACT_OUTPUTS.sha256"
 fi
 printf '%s  %s\n' e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$old"|sha256sum --strict -c -
 cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
