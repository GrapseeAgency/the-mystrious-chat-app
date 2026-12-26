#!/usr/bin/env bash
# Exact existing V11 actual root/fork forensic only; no render or save.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 0 ]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";P="$here/maple_v11_root_fork_anatomy_diagnostic.py";plan="$base/maple-v11-structural-scout-root-profile-fixed-v1/visual-plan.json"
master="$base/japanese-maple/native-author-guarded-structural-v11/Japanese-Maple-Structural-V11.blend";opt="$base/japanese-maple/native-structural-scout-v11-root-profile-fixed/root-adult-matched-v11-root-profile-fixed"
G="$base/no_network_official_blender_432_exec.py";rt=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64
for f in "$P" "$plan" "$master" "$opt/native-exposures.jsonl" "$opt/root-adult-matched-v11-root-profile-fixed-f0366.png" "$opt/safe-archive/archive-receipt.json" "$G" "$rt/blender";do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 cbc90ddb8ec8d442356bacc910fb3092d754246d37c6301fafa2d7a8651fe1d8 "$P" \
 5ecd175a642c78192a3c79c13b46c721fa42fddab395012151f9b638214caa42 "$plan" \
 e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$master" \
 6b8be9fa7b2db58f340452dc22210401335da695220f564d8de6505d144deebb "$opt/native-exposures.jsonl" \
 f1394c7a3b084161b785d1dbed6e014e2e3bb12f5a3d6c62cb5f615b51c05a36 "$opt/root-adult-matched-v11-root-profile-fixed-f0366.png" \
 efcc102ac7e02d0f18aa701a8ae613c8302023c72396c8a69c823445172592b0 "$opt/safe-archive/archive-receipt.json" \
 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" \
 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender"|sha256sum --strict -c -
python3 -B - "$plan" "$base" "$rt" "$P" "$opt/root-adult-matched-v11-root-profile-fixed-f0366.png" <<'PY'
import json,hashlib,sys,ast
from pathlib import Path
from PIL import Image
p,b,r,s,img=map(Path,sys.argv[1:]);q=json.loads(p.read_text())
def ck(base,relative,h):
 f=Path(relative);assert not f.is_absolute() and '..'not in f.parts
 u=base/f;assert u.is_file()and not u.is_symlink()and hashlib.file_digest(u.open('rb'),'sha256').hexdigest()==h
for n,h in q['provenance'].items():ck(b,n,h)
for n,h in q['code'].items():ck(p.parent,n,h)
for n,h in q['official_runtime']['oidn'].items():ck(r,n,h)
a=ast.parse(s.read_text());pix=next(ast.literal_eval(x.value)for x in a.body if isinstance(x,ast.Assign)and any(isinstance(v,ast.Name)and v.id=='PIX'for v in x.targets));m=Image.open(img).convert('RGB')
assert m.size==(432,432)and hashlib.sha256(m.tobytes()).hexdigest()=='67a756614a02e30d99fc883876a7e1fe4434278dd4a56920f3d11b5913579f90' and all(m.getpixel((x,y))==rgb for lab,x,y,rgb in pix)
PY
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/japanese-maple/native-v11-root-fork-anatomy-diagnostic-v1";test ! -e "$w"&&test ! -L "$w";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 printf '%s %s\n' e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$master" cbc90ddb8ec8d442356bacc910fb3092d754246d37c6301fafa2d7a8651fe1d8 "$P"|sha256sum --strict -c -
 date -u '+Actual V11 f366 root lobes and upper-fork pixels native forensic %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$plan" "$w/ray-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/ray-proof.json";sha256sum "$w/ray-proof.json"
printf '%s %s\n' e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$master"|sha256sum --strict -c -
