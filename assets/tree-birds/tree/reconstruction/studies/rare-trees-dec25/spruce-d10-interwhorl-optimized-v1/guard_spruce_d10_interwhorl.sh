#!/usr/bin/env bash
# Exact one-species D10 juvenile interwhorl source or one independent scope.
# Original native guard and caps, fresh outputs only, no native render.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/spruce-d10-interwhorl-optimized-v1";g="$base/no_network_native_exec.py";manifest="$here/NATIVE_INPUTS.sha256";pin=54b2b07305759016d93dfff5b26039fcfe72c6c8d71d1682feabfc279c7e5400
old="$base/colorado-blue-spruce/native-author-guarded-d9-import-anchored";root="$base/colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1";master0="$old/Colorado-Blue-Spruce-Native-D9.blend";author0="$old/author-proof.json";new="$root/Colorado-Blue-Spruce-Native-D10.blend";newproof="$root/author-proof.json"
test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 4 ]||exit 30;mode="$1";mp="$2";ap="$3";prev="$4"
case "$mode" in baseline-raw|author|verify-source|verify-young|verify-mature|verify-original-needle|verify-original-root) ;;*) exit 30;;esac
[[ "$mp" =~ ^[a-f0-9]{64}$ ]]&&[[ "$ap" =~ ^[a-f0-9]{64}$ ]]&&[[ "$prev" == - || "$prev" =~ ^[a-f0-9]{64}$ ]]||exit 30
[ "$(sha256sum "$manifest"|cut -d' ' -f1)" = "$pin" ]||exit 30
cd "$base";while read -r h p;do test "${#h}" = 64&&test -f "$p"&&test ! -L "$p";done <"$manifest";sha256sum --strict -c "$manifest"
python3 -B - "$here" <<'PY'
import ast,symtable,builtins,sys
from pathlib import Path
for n in ('spruce_d10_interwhorl_source.py','spruce_d10_native_interwhorl.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def check(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[check(q)for q in t.get_children()]
 check(t)
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
if [ "$mode" = baseline-raw ]||[ "$mode" = author ];then
 [ "$mp" = 6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60 ]&&[ "$ap" = cd91ef1825559b112007bff3e72838a53c4eb4fb206424aad7be59195aaeea8f ]||exit 30
 source="$master0";author="$author0"
 if [ "$mode" = baseline-raw ];then
  [ "$prev" = - ]||exit 30;wall=75s;w="$root/baseline-raw";out="$w/proof.json"
 else
  [ "$prev" != - ]||exit 30;p="$root/baseline-raw/proof.json";test -f "$p"&&test ! -L "$p";printf '%s  %s\n' "$prev" "$p"|sha256sum --strict -c -
  python3 -B - "$p" "$mp" "$ap" <<'CHECK'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']=='baseline-raw'and q['native_sha256']==sys.argv[2]and q['author_sha256']==sys.argv[3]and q['previous_source_sha256']=='-'and q['actual_exact_full_raw_D9_ledger_with_roster']['scene_object_count']==17555 and q['actual_exact_full_raw_D9_ledger_with_roster']['actual_inherited_unique_mesh_count']==8813
CHECK
  wall=120s;w="$root/author-scope";out="$newproof"
 fi
else
 source="$new";author="$newproof";wall=75s;w="$root/$mode";out="$w/proof.json"
 test -d "$root"&&test ! -L "$root"&&test -f "$source"&&test ! -L "$source"&&test -f "$author"&&test ! -L "$author"
 if [ "$mode" = verify-source ];then [ "$prev" = - ]||exit 30
 else
  p="$root/verify-source/proof.json";test -f "$p"&&test ! -L "$p";printf '%s  %s\n' "$prev" "$p"|sha256sum --strict -c -
  python3 -B - "$p" "$mp" "$ap" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']=='verify-source'and q['native_sha256']==sys.argv[2]and q['author_sha256']==sys.argv[3]and q['actual_all_old_D9_source_normalized_exact']
PY
 fi
fi
printf '%s  %s\n' "$mp" "$source" "$ap" "$author"|sha256sum --strict -c -
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 if [ "$mode" = baseline-raw ];then test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root";fi
 if [ "$mode" = author ];then test -d "$root"&&test ! -L "$root"&&test ! -e "$new"&&test ! -L "$new";fi
 test ! -e "$w"&&test ! -L "$w"&&test ! -e "$out"&&test ! -L "$out";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u "+Spruce D10 actual short living interwhorl shoots $mode %FT%TZ" >"$w/native.log"
 /usr/bin/timeout --kill-after=9s "$wall" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$source" --threads 2 --python-exit-code 17 -P "$here/spruce_d10_native_interwhorl.py" -- "$mode" "$mp" "$ap" "$prev" "$out" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' "$mp" "$source" "$ap" "$author"|sha256sum --strict -c -
 if [ "$mode" = author ];then
  test -s "$new";python3 -B - "$new" "$out" <<'PY'
import json,sys,hashlib
from pathlib import Path
q=json.load(open(sys.argv[2]));p=Path(sys.argv[1]);assert q['native_bytes']==p.stat().st_size and len(q['actual_new_native_twigs'])==18 and q['actual_new_individual_needle_count']==501 and len(q['actual_independent_full_raw_D9_baseline_sha256'])==64
with p.open('rb')as f:assert q['native_sha256']==hashlib.file_digest(f,'sha256').hexdigest()
PY
  sha256sum "$new" "$out" >"$w/EXACT_OUTPUTS.sha256"
 else
  python3 -B - "$out" "$mode" "$mp" "$ap" "$prev" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['author_sha256']==sys.argv[4]and q['previous_source_sha256']==sys.argv[5]
PY
  sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256"
 fi
 printf '%s  %s\n' 6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60 "$master0"|sha256sum --strict -c -
 cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
