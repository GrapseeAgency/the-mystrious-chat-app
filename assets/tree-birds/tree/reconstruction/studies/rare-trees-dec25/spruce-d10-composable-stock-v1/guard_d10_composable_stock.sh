#!/usr/bin/env bash
# Three fresh independent source scopes then pure collector; same one native
# gate and existing 75s per scope. Existing exact D10 master immutable.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/spruce-d10-composable-stock-v1";g="$base/no_network_native_exec.py";manifest="$here/NATIVE_INPUTS.sha256";pin=0d5cc5fda3af292751d75ba167f24db80dea9c4d36b1d94e3b7d000924b94bc3
old="$base/colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1";master="$old/Colorado-Blue-Spruce-Native-D10.blend";author="$old/author-proof.json";root="$base/colorado-blue-spruce/native-reopen-d10-source-composable-v1";diag="$base/colorado-blue-spruce/native-d10-material-canonical-diagnostic-v1/proof.json"
test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 2 ]||exit 30;mode="$1";prev="$2";mp=8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66;ap=6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e;dp=f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541
case "$mode" in scene-a|scene-b|new-source|verify-young|verify-mature|verify-original-needle|verify-original-root) ;;*)exit 30;;esac
[[ "$prev" == - || "$prev" =~ ^[a-f0-9]{64}$ ]]||exit 30
[ "$(sha256sum "$manifest"|cut -d' ' -f1)" = "$pin" ]||exit 30
cd "$base";while read -r h p;do test "${#h}" = 64&&test -f "$p"&&test ! -L "$p";done <"$manifest";sha256sum --strict -c "$manifest"
printf '%s  %s\n' "$mp" "$master" "$ap" "$author" "$dp" "$diag" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum --strict -c -
python3 -B - "$here" "$diag" "$mp" "$ap" <<'PY'
import ast,symtable,builtins,sys,json
from pathlib import Path
for n in ('spruce_d10_interwhorl_source.py','spruce_d10_native_interwhorl.py','d10_composable_source_proof.py','collect_independent_source.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def check(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[check(q)for q in t.get_children()]
 check(t)
q=json.load(open(sys.argv[2]));assert q['complete']and q['native_sha256']==sys.argv[3]and q['source_author_sha256']==sys.argv[4]and q['actual_native_material_and_driver_canonical_exact_tuple_list_only']and q['actual_original_native_source_unchanged']
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
w="$root/$mode";out="$w/proof.json"
if [[ "$mode" = scene-* || "$mode" = new-source ]];then [ "$prev" = - ]||exit 30;script="$here/d10_composable_source_proof.py";args=("$mode" "$out")
else script="$here/spruce_d10_native_interwhorl.py";args=("$mode" "$mp" "$ap" "$prev" "$dp" "$out");[[ "$prev" =~ ^[a-f0-9]{64}$ ]]||exit 30;p="$root/verify-source/proof.json";test -f "$p"&&test ! -L "$p";printf '%s  %s\n' "$prev" "$p"|sha256sum --strict -c -
 python3 -B - "$p" "$mp" "$ap" "$dp" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']=='verify-source'and q['native_sha256']==sys.argv[2]and q['author_sha256']==sys.argv[3]and q['actual_all_old_D9_source_normalized_exact']and q['actual_material_canonical_diagnostic_sha256']==sys.argv[4]and q['actual_all_three_native_source_scopes_exact']
PY
fi
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 if [ ! -e "$root" ];then test ! -L "$root";mkdir -m700 "$root";fi
 test -d "$root"&&test ! -L "$root"&&test ! -e "$w"&&test ! -L "$w";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u "+D10 actual composable independent $mode %FT%TZ" >"$w/native.log"
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$script" -- "${args[@]}" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' "$mp" "$master" "$ap" "$author" "$dp" "$diag"|sha256sum --strict -c -
 python3 -B - "$out" "$mode" "$mp" "$ap" "$prev" "$dp" <<'PY'
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);q=json.loads(p.read_bytes());m=sys.argv[2]
assert q['complete']and q['mode']==m and q['native_sha256']==sys.argv[3]and q['author_sha256']==sys.argv[4]and q['actual_material_canonical_diagnostic_sha256']==sys.argv[6]
if m.startswith('scene-'):
 z=q['actual_exact_old_scene_row_chunk'];r=p.parent/'exact-canonical-rows.jsonl';assert r.is_file()and not r.is_symlink()and r.stat().st_size==z['actual_record_file_bytes']
 with r.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==z['actual_record_file_sha256']
elif m!='new-source':assert q['previous_source_sha256']==sys.argv[5]
PY
 sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256";cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
