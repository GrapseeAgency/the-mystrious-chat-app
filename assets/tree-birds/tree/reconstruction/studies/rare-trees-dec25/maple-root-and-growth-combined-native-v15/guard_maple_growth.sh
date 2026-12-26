#!/usr/bin/env bash
# Root sole one-native-lane operator. Exact previous full V12 independent
# annual/flight acceptance prerequisite. Original 120s/75s and 2 CPU/7GiB
# no-network / disable-autoexec native safety caps, no retry, no render.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/maple-root-and-growth-combined-native-v15";g="$base/no_network_native_exec.py";manifest="$here/NATIVE_INPUTS.sha256"
root="$base/japanese-maple/native-author-guarded-root-growth-v15";master="$root/Japanese-Maple-Root-and-Growth-V15.blend";auth="$root/author-proof.json";old="$base/japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed/Japanese-Maple-Adult-Year-V12.blend";oa="$base/japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed/author-proof.json";accept="$base/japanese-maple/root-and-growth-combined-source-v15-expectations/v12-and-root-accepted-inputs.json"
op=f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693;oap=0012c9254b8eb28d90d691f54753a93748a61c471b39fc0a274db63cc9c548b6
[ -n "${RARE_NATIVE_SLOT:-}" ]||exit 29;[ "$#" = 6 ]||exit 30
mode="$1";cp="$2";mp="$3";ap="$4";stock="$5";ref="$6"
valid(){ [[ "$1" =~ ^[a-f0-9]{64}$ ]]; }
valid "$cp"&&valid "$mp"&&valid "$ap"&&{ [ "$stock" = - ]||valid "$stock"; }&&{ [ "$ref" = - ]||valid "$ref"; }||exit 30
case "$mode" in author|verify-source|reference-140|reference-250|reference-280|reference-312|reference-345|candidate-140|candidate-250|candidate-280|candidate-312|candidate-345|root-001|root-020|root-040|root-064|root-366|root-845|root-1085);;*)exit 30;;esac
[ "$(sha256sum "$manifest"|cut -d' ' -f1)" = 5385cbe989454af71db977d5e8cfcc8c2be9fde4939a2935a0ea8c05e8f3d329 ]||exit 30
cd "$base";while read -r h p;do test "${#h}" = 64&&test -f "$p"&&test ! -L "$p";done <"$manifest";sha256sum --strict -c "$manifest"
test -f "$accept"&&test ! -L "$accept";printf '%s  %s\n' "$cp" "$accept" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum --strict -c -
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
python3 -B - "$here" "$accept" "$op" "$oap" <<'PY'
import ast,symtable,builtins,sys,json
from pathlib import Path
for n in ('maple_persistent_growth_native.py','maple_growth_native_witness.py','prepare_growth_native_contract.py','bind_growth_after_adult_year.py','prepare_combined_native_contract.py','maple_root_physical_native_witness.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def ck(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[ck(q)for q in t.get_children()]
 ck(t)
a=json.loads(Path(sys.argv[2]).read_bytes());assert a['native_sha256']==sys.argv[3]and a['author_sha256']==sys.argv[4]and a['actual_exact_original_adult_year_and_flight_dynamic_prerequisite'] and a['actual_all_398_wing_release_rows_preserved']
PY
case "$mode" in
 author)test "$mp" = "$op"&&test "$ap" = "$oap"&&test "$stock" = -&&test "$ref" = -;source="$old";sa="$oa";w="$root/author-scope";out="$auth";wall=120s;script="$here/maple_persistent_growth_native.py";args=(author "$cp" "$mp" "$ap" "$out");;
 verify-source)test "$stock" = -&&test "$ref" = -;source="$master";sa="$auth";w="$root/verify-source";out="$w/proof.json";wall=75s;script="$here/maple_persistent_growth_native.py";args=(verify-source "$cp" "$mp" "$ap" "$out");;
 root-*)valid "$stock"&&test "$ref" = -||exit 30;source="$master";sa="$auth";w="$root/$mode";out="$w/proof.json";wall=75s;script="$here/maple_root_physical_native_witness.py";sp="$root/verify-source/proof.json";test -f "$sp"&&test ! -L "$sp";printf '%s  %s\n' "$stock" "$sp"|sha256sum --strict -c -;python3 -B - "$sp" "$mp" "$ap" <<'CHECK'
import json,sys
q=json.load(open(sys.argv[1]));assert q['actual_independent_native_source_reopen']and q['native_sha256']==sys.argv[2]and q['source_author_sha256']==sys.argv[3]and q['source_exact_combined_pure_sha256']=='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb'
CHECK
 args=("${mode#root-}" "$cp" "$mp" "$ap" "$out");;
 reference-*)test "$mp" = "$op"&&test "$ap" = "$oap"&&test "$stock" = -&&test "$ref" = -;source="$old";sa="$oa";w="$root/$mode";out="$w/proof.json";wall=75s;script="$here/maple_growth_native_witness.py";args=(reference "${mode#reference-}" "$cp" "$mp" "$ap" - "$out");;
 candidate-*)valid "$stock"&&valid "$ref"||exit 30;source="$master";sa="$auth";w="$root/$mode";out="$w/proof.json";wall=75s;script="$here/maple_growth_native_witness.py";s="$root/verify-source/proof.json";r="$root/reference-${mode#candidate-}/proof.json";test -f "$s"&&test ! -L "$s"&&test -f "$r"&&test ! -L "$r";printf '%s  %s\n' "$stock" "$s" "$ref" "$r"|sha256sum --strict -c -;python3 -B - "$s" "$r" "$mp" "$ap" "$op" "$oap" <<'PY'
import sys,json
s=json.load(open(sys.argv[1]));r=json.load(open(sys.argv[2]));assert s['actual_independent_native_source_reopen']and s['native_sha256']==sys.argv[3]and s['source_author_sha256']==sys.argv[4]and r['mode']=='reference'and r['native_sha256']==sys.argv[5]and r['source_author_sha256']==sys.argv[6]and r['actual_readonly_diagnostic_complete']
PY
 args=(candidate "${mode#candidate-}" "$cp" "$mp" "$ap" "$ref" "$out");;
esac
test -f "$source"&&test ! -L "$source"&&test -f "$sa"&&test ! -L "$sa";printf '%s  %s\n' "$mp" "$source" "$ap" "$sa"|sha256sum --strict -c -
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 if [ "$mode" = author ];then test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root";fi
 test -d "$root"&&test ! -L "$root"&&test ! -e "$w"&&test ! -L "$w"&&test ! -e "$out"&&test ! -L "$out";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u '+Maple V15 combined root-growth single exact native scope %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s "$wall" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$source" --threads 2 --python-exit-code 17 -P "$script" -- "${args[@]}" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' "$mp" "$source" "$ap" "$sa" "$op" "$old" "$oap" "$oa"|sha256sum --strict -c -
 if [ "$mode" = author ];then test -s "$master";python3 -B - "$master" "$auth" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);q=json.loads(Path(sys.argv[2]).read_bytes());assert q['native_bytes']==p.stat().st_size and q['actual_candidate_native_pose_proof']['actual_source_native_key_arc_contraction_count_over1mm']==0 and not q['actual_artistic_acceptance']
with p.open('rb')as f:assert q['native_sha256']==hashlib.file_digest(f,'sha256').hexdigest()
PY
  sha256sum "$master" "$out" >"$w/EXACT_OUTPUTS.sha256"
 else
  python3 -B - "$out" "$mode" "$mp" "$ap" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['native_sha256']==sys.argv[3]and q['source_author_sha256']==sys.argv[4];m=sys.argv[2]
if m=='verify-source':assert q['actual_independent_native_source_reopen']
elif m.startswith('root-'):assert q['actual_independent_native_root_physical_gate'] and q['actual_root_frame']==int(m.split('-')[1])
else:assert q['actual_readonly_diagnostic_complete']and q['mode']==m.split('-')[0]and q['actual_native_witness']['actual_source_frame']==int(m.split('-')[1])
PY
  sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256"
 fi
 cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
