#!/usr/bin/env bash
# Root-only immutable same-master, read-only full chronology scopes.
# Original unchanged 75s / 2CPU /7GiB / stock native no-network guard.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/eucalyptus-e7-chronological-restore-composable-v11";oldhere="$base/eucalyptus-e7-cortex-id-fixed-v1";g="$base/no_network_native_exec.py"
root="$base/rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed";new="$root/restore-composable-v1";master="$root/Rainbow-Eucalyptus-Native-E7.blend";auth="$root/author-proof.json";old="$base/rainbow-eucalyptus/native-e61-scar-continuity/Rainbow-Eucalyptus-Native-E6-1.blend";oldauth="$base/rainbow-eucalyptus/native-e61-scar-continuity/author-proof.json"
mp=1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0;ap=db5968f8a77a8407105c9058a91b400b5097a8fafb634027b6d65dbae2bac342;pp=9c9363dfb255d1eee6e1621c88f4c0d52a1f086f940cc006b92daf86d12640fa;failed=6815f3ad6d9a952f439f66205bc40efa4029feae0a2933ec3b2bbb3f4a408f32;oldpin=62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262;oldap=0a992caee31afb64c323bd67cbc9228dbef39e358e5b170e29d47b7c6eedc443
test -n "${RARE_NATIVE_SLOT:-}"||exit 29;test "$#" -eq 2||exit 30;mode="$1";prev="$2"
[[ "$prev" =~ ^[a-f0-9]{64}$ ]]||exit 30
case "$mode" in world)test "$prev" = "$pp";;source-0|source-1|source-2|source-3)test -f "$new/world/proof.json"&&test ! -L "$new/world/proof.json";printf '%s  %s\n' "$prev" "$new/world/proof.json"|sha256sum --strict -c -;;*)exit 30;;esac
w="$new/$mode";out="$w/proof.json";cd "$base"
printf '%s  %s\n' a3e964cfae4e20ded72cc8425e3cef17d63fb65b00d8c1be1367880e3d524b98 "$oldhere/NATIVE_INPUTS.sha256" cc21fa65b0484675d7d6cbc76ff3df089e1cd74fd240f5783eb81b04d1919064 "$here/EXACT_SOURCE.sha256"|sha256sum --strict -c -
for m in "$oldhere/NATIVE_INPUTS.sha256" "$here/EXACT_SOURCE.sha256";do
 while read -r h p;do test "${#h}" = 64&&test -f "$p"&&test ! -L "$p";done <"$m"
 sha256sum --strict -c "$m"
done
test -x /usr/bin/blender&&test ! -L /usr/bin/blender
printf '%s  %s\n' 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum --strict -c -
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
python3 -B - "$here" <<'PY'
import ast,symtable,builtins,sys
from pathlib import Path
for n in ('e7_restore_sections.py','assemble_e7_exact_restore_sections.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def check(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[check(q)for q in t.get_children()]
 check(t)
PY
pins(){ printf '%s  %s\n' "$mp" "$master" "$ap" "$auth" "$pp" "$root/scope-inputs.json" "$failed" "$root/restore/native.log" "$oldpin" "$old" "$oldap" "$oldauth"|sha256sum --strict -c -;test ! -e "$root/restore/proof.json";}
pins
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 pins
 case "$mode" in world)test ! -e "$new"&&test ! -L "$new";mkdir -m700 "$new";;*)test -d "$new"&&test ! -L "$new";printf '%s  %s\n' "$prev" "$new/world/proof.json"|sha256sum --strict -c -;;esac
 test ! -e "$w"&&test ! -L "$w";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u '+E7 distinct exact full chronology restore scope %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$here/e7_restore_sections.py" -- "$mode" "$prev" "$out" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out"
 python3 -B - "$out" "$mode" "$mp" "$ap" "$prev" "$pp" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);q=json.loads(p.read_bytes());assert q['complete']and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['source_author_sha256']==sys.argv[4]and q['previous_receipt_sha256']==sys.argv[5]and q['source_exact_all_nine_date_inputs_sha256']==sys.argv[6] and q['actual_exact_chronological_frames']==[43,85,241,261,423,506,593,672,696] and q['actual_restored_frame']==43
if q['mode']=='world':
 r=q['actual_native_world_restore'];assert r['actual_all_6416_world_basis_parent_condition_before_after_exact']and r['actual_all_20_scar_geometry_and_render_chronology_before_after_exact']and len(r['actual_all_6416_world_row_hashes'])==6416
else:
 r=q['actual_native_source_restore_section'];assert r['actual_all_section_source_and_persistent_rows_exact']and len(r['actual_source_row_digests'])==1604;assert len(r['actual_local_canonical_streams'])==4
 for w in r['actual_local_canonical_streams']:
  f=p.parent/w['name'];assert f.is_file() and not f.is_symlink()and f.stat().st_size==w['bytes']
  with f.open('rb')as h:assert hashlib.file_digest(h,'sha256').hexdigest()==w['sha256']
PY
 pins
 sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256";cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
