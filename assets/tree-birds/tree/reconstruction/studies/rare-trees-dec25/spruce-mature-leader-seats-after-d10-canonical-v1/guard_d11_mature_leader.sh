#!/usr/bin/env bash
# Root-coordinated sole native scope; exact accepted D10 dynamic parent pin.
# Same original 2 CPU / 7GiB no-network / disable-autoexec / 120s /75s cap.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/spruce-mature-leader-seats-after-d10-canonical-v1";g="$base/no_network_native_exec.py";manifest="$here/NATIVE_INPUTS.sha256"
root="$base/colorado-blue-spruce/native-author-guarded-d11-mature-leader-after-d10-canonical-v1";master="$root/Colorado-Blue-Spruce-Native-D11.blend";auth="$root/author-proof.json";old="$base/colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1/Colorado-Blue-Spruce-Native-D10.blend";oa="$base/colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1/author-proof.json";input="$base/colorado-blue-spruce/d11-mature-leader-physical-expectations-v1/d10-canonical-accepted-inputs.json"
[ -n "${RARE_NATIVE_SLOT:-}" ]||exit 29;[ "$#" = 5 ]||exit 30
mode="$1";cp="$2";mp="$3";ap="$4";sp="$5";valid(){ [[ "$1" =~ ^[a-f0-9]{64}$ ]]; };valid "$cp"&&valid "$mp"&&valid "$ap"&&{ [ "$sp" = - ]||valid "$sp"; }||exit 30
case "$mode" in author|verify-source|pose-043|pose-241|pose-423|pose-593);;*)exit 30;;esac
[ "$(sha256sum "$manifest"|cut -d' ' -f1)" = 3acf58c5489dcd26c6554968793173b4b4fd47e9daf0fab15e104f06abe702a4 ]||exit 30
cd "$base";while read -r h p;do test "${#h}" = 64&&test -f "$p"&&test ! -L "$p";done <"$manifest";sha256sum --strict -c "$manifest"
test -f "$input"&&test ! -L "$input";printf '%s  %s\n' "$cp" "$input" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum --strict -c -
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
readarray -t v < <(python3 -B - "$here" "$input" "$old" "$oa" <<'PY'
import ast,symtable,builtins,sys,json,hashlib
from pathlib import Path
for n in ('spruce_d11_native_seats.py','bind_d10_before_mature_leader.py','spruce_mature_leader_seats_spacing_fixed.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def ck(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[ck(q)for q in t.get_children()]
 ck(t)
a=json.loads(Path(sys.argv[2]).read_bytes());assert a['actual_D10_mature_geometry_and_earlier_source_retained']and a['source_D11_pure_sha256']=='8a33da221032d6b41a0f59517a527ccc52a83046f20b5ef880a45183c3b14831'and a['actual_exact_D10_independent_original_raw_baseline_sha256']=='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff'and a['actual_exact_D10_material_canonical_diagnostic_sha256']=='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541'
for i,n in ((3,'source_D10_native_sha256'),(4,'source_D10_author_sha256')):
 p=Path(sys.argv[i]);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==a[n]
 print(a[n])
PY
);[ "${#v[@]}" = 2 ]||exit 30;op="${v[0]}";oap="${v[1]}"
if [ "$mode" = author ];then
 test "$mp" = "$op"&&test "$ap" = "$oap"&&test "$sp" = -;source="$old";sa="$oa";w="$root/author-scope";out="$auth";wall=120s
else
 source="$master";sa="$auth";w="$root/$mode";out="$w/proof.json";wall=75s
 if [ "$mode" = verify-source ];then test "$sp" = -;else valid "$sp";p="$root/verify-source/proof.json";test -f "$p"&&test ! -L "$p";printf '%s  %s\n' "$sp" "$p"|sha256sum --strict -c -;python3 -B - "$p" "$mp" "$ap" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete'] and q['mode']=='verify-source'and q['native_sha256']==sys.argv[2]and q['source_author_sha256']==sys.argv[3]and q['actual_original_full_D10_normalized_source_and_all_native_timing_exact']
PY
 fi
fi
test -f "$source"&&test ! -L "$source"&&test -f "$sa"&&test ! -L "$sa";printf '%s  %s\n' "$mp" "$source" "$ap" "$sa"|sha256sum --strict -c -
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 if [ "$mode" = author ];then test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root";fi
 test -d "$root"&&test ! -L "$root"&&test ! -e "$w"&&test ! -L "$w"&&test ! -e "$out"&&test ! -L "$out";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u '+D11 actual mature upper leader source once %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s "$wall" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$source" --threads 2 --python-exit-code 17 -P "$here/spruce_d11_native_seats.py" -- "$mode" "$cp" "$mp" "$ap" "$out" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' "$mp" "$source" "$ap" "$sa" "$op" "$old" "$oap" "$oa"|sha256sum --strict -c -
 if [ "$mode" = author ];then
  test -s "$master";python3 -B - "$master" "$auth" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);q=json.loads(Path(sys.argv[2]).read_bytes());assert q['native_bytes']==p.stat().st_size and q['actual_native_source_1298_real_physical_stations'] and not q['actual_artistic_acceptance']
with p.open('rb')as f:assert q['native_sha256']==hashlib.file_digest(f,'sha256').hexdigest()
PY
  sha256sum "$master" "$out" >"$w/EXACT_OUTPUTS.sha256"
 else
  python3 -B - "$out" "$mode" "$mp" "$ap" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete'] and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['source_author_sha256']==sys.argv[4]
PY
  sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256"
 fi
 cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
