#!/usr/bin/env bash
# Root only: one original bounded author/independent stock scope at a time.
# Stock 4.3.2, same exact no-network and autoexec-disabled 2CPU / 7GiB /
# 120s author and 75s read-only source caps. No render, no source overwrite.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/eucalyptus-e7-cortex-id-fixed-v1";g="$base/no_network_native_exec.py";m="$here/NATIVE_INPUTS.sha256"
root="$base/rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed";old="$base/rainbow-eucalyptus/native-e61-scar-continuity/Rainbow-Eucalyptus-Native-E6-1.blend";oldauth="$base/rainbow-eucalyptus/native-e61-scar-continuity/author-proof.json";master="$root/Rainbow-Eucalyptus-Native-E7.blend";auth="$root/author-proof.json"
oldpin=62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262;oldap=0a992caee31afb64c323bd67cbc9228dbef39e358e5b170e29d47b7c6eedc443
[ -n "${RARE_NATIVE_SLOT:-}" ]||exit 29
[ "$#" = 4 ]||exit 30
mode="$1";mp="$2";ap="$3";pp="$4"
[[ "$mp" =~ ^[a-f0-9]{64}$ ]]&&[[ "$ap" =~ ^[a-f0-9]{64}$ ]]&&[[ "$pp" == - || "$pp" =~ ^[a-f0-9]{64}$ ]]||exit 30
case "$mode" in author|baseline|static|date-043|date-085|date-241|date-261|date-423|date-506|date-593|date-672|date-696|root-ray-261|restore);;*)exit 30;;esac
[ "$(sha256sum "$m"|cut -d' ' -f1)" = a3e964cfae4e20ded72cc8425e3cef17d63fb65b00d8c1be1367880e3d524b98 ]||exit 30
cd "$base"
while read -r h p;do test "${#h}" = 64 && test -f "$p" && test ! -L "$p";done <"$m"
sha256sum --strict -c "$m"
test -x /usr/bin/blender&&test ! -L /usr/bin/blender
printf '%s  %s\n' 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum --strict -c -
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
python3 -B - "$here" <<'PY'
import ast,symtable,builtins,sys
from pathlib import Path
for n in ('e7_cortex_source.py','e7_cortex_material.py','e7_native_cortex.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def check(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[check(q)for q in t.get_children()]
 check(t)
PY
if [ "$mode" = author ];then
 test "$mp" = "$oldpin"&&test "$ap" = "$oldap"&&test "$pp" = -;source="$old";sa="$oldauth";w="$root/author-scope";out="$auth";wall=120s
else
 source="$master";sa="$auth";w="$root/$mode";out="$w/proof.json";wall=75s
 test -f "$master"&&test ! -L "$master"&&test -f "$auth"&&test ! -L "$auth"
 printf '%s  %s\n' "$mp" "$master" "$ap" "$auth"|sha256sum --strict -c -
 python3 -B - "$auth" "$master" "$mp" <<'PY'
import json,sys,pathlib
q=json.load(open(sys.argv[1]));assert q['native_bytes']==pathlib.Path(sys.argv[2]).stat().st_size and q['native_sha256']==sys.argv[3]and q['source_E61_sha256']=='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262'
PY
 case "$mode" in
 baseline) test "$pp" = -;;
 static) test -f "$root/baseline/proof.json"&&test ! -L "$root/baseline/proof.json";printf '%s  %s\n' "$pp" "$root/baseline/proof.json"|sha256sum --strict -c -;;
 restore)test -f "$root/scope-inputs.json"&&test ! -L "$root/scope-inputs.json";printf '%s  %s\n' "$pp" "$root/scope-inputs.json"|sha256sum --strict -c -;;
 *)test -f "$root/static/proof.json"&&test ! -L "$root/static/proof.json";printf '%s  %s\n' "$pp" "$root/static/proof.json"|sha256sum --strict -c -;;
 esac
fi
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 printf '%s  %s\n' "$mp" "$source" "$ap" "$sa" "$oldpin" "$old" "$oldap" "$oldauth"|sha256sum --strict -c -
 if [ "$mode" = author ];then test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root";fi
 test ! -e "$w"&&test ! -L "$w"&&test ! -e "$out"&&test ! -L "$out";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u '+E7 exact rooted cortex native scope %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s "$wall" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$source" --threads 2 --python-exit-code 17 -P "$here/e7_native_cortex.py" -- "$mode" "$mp" "$ap" "$pp" "$out" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out"
 if [ "$mode" = author ];then
  test -s "$master";python3 -B - "$master" "$out" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);q=json.loads(Path(sys.argv[2]).read_bytes());assert q['native_bytes']==p.stat().st_size and q['actual_source_and_world_baseline']['actual_all_6416_source_persistent_world_and_basis_exact'] and q['actual_original_and_new_driver_inventory']['all_actual_native_driver_count']==17767 and not q['actual_artistic_acceptance']
with p.open('rb')as f:assert q['native_sha256']==hashlib.file_digest(f,'sha256').hexdigest()
PY
  sha256sum "$master" "$out" >"$w/EXACT_OUTPUTS.sha256"
 else
  python3 -B - "$out" "$mode" "$mp" "$ap" "$pp" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['source_author_sha256']==sys.argv[4]and q['previous_receipt_sha256']==sys.argv[5]
PY
  sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256"
 fi
 printf '%s  %s\n' "$mp" "$source" "$ap" "$sa" "$oldpin" "$old" "$oldap" "$oldauth"|sha256sum --strict -c -
 cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
