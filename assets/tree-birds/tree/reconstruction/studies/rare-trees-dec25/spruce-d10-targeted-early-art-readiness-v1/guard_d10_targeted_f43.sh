#!/usr/bin/env bash
# Root-only actual candidate targeted physical readiness, not complete
# D10 independent source acceptance. One original stock 4.3.2 75s,
# no-network/autoexec-disabled 2CPU/7GiB. No render or source save.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/spruce-d10-targeted-early-art-readiness-v1";manifest="$here/NATIVE_INPUTS.sha256";g="$base/no_network_native_exec.py"
old="$base/colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1";master="$old/Colorado-Blue-Spruce-Native-D10.blend";author="$old/author-proof.json";root="$base/colorado-blue-spruce/native-d10-targeted-early-art-readiness-v1"
mp=8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66;ap=6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e
test -n "${RARE_NATIVE_SLOT:-}"||exit 29;test "$#" = 2||exit 30;mode="$1";prev="$2"
case "$mode" in local-source)test "$prev" = -;;f43-physical|f43-original-needles)[[ "$prev" =~ ^[a-f0-9]{64}$ ]];p="$root/local-source/proof.json";test -f "$p"&&test ! -L "$p";printf '%s  %s\n' "$prev" "$p"|sha256sum --strict -c -;;*)exit 30;;esac
[ "$(sha256sum "$manifest"|cut -d' ' -f1)" = ce60ed33b1208cd7b7e895fcaf0648069e3547399b78a367dbe8fb20c61a3271 ]||exit 30
cd "$base";while read -r h p;do test "${#h}" = 64&&test -f "$p"&&test ! -L "$p";done <"$manifest";sha256sum --strict -c "$manifest"
printf '%s  %s\n' "$mp" "$master" "$ap" "$author" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum --strict -c -
test -x /usr/bin/blender&&test ! -L /usr/bin/blender
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
python3 -B - "$here/d10_targeted_f43.py" <<'PY'
import ast,symtable,builtins,sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text();ast.parse(s);t=symtable.symtable(s,str(p),'exec');d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
def check(t):
 bad=[(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];assert not bad,bad
 for q in t.get_children():check(q)
check(t)
PY
w="$root/$mode";out="$w/proof.json"
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 if [ "$mode" = local-source ];then test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root";else printf '%s  %s\n' "$prev" "$root/local-source/proof.json"|sha256sum --strict -c -;fi
 test ! -L "$root"&&test ! -e "$w"&&test ! -L "$w"&&test ! -e "$out"&&test ! -L "$out";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 printf '%s  %s\n' "$mp" "$master" "$ap" "$author"|sha256sum --strict -c -
 date -u '+D10 targeted actual juvenile source/art candidate only %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$here/d10_targeted_f43.py" -- "$mode" "$prev" "$out" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' "$mp" "$master" "$ap" "$author"|sha256sum --strict -c -
 python3 -B - "$out" "$mode" "$mp" "$ap" "$prev" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['source_author_sha256']==sys.argv[4]and q['previous_receipt_sha256']==sys.argv[5]and not q['actual_complete_original_D10_independent_source_acceptance']and not q['actual_artistic_acceptance']
PY
 sha256sum "$out" >"$w/EXACT_OUTPUTS.sha256";cat "$w/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
