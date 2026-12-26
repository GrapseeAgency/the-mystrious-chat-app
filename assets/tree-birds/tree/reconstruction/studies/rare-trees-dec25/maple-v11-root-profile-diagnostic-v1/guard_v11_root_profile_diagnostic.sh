#!/usr/bin/env bash
# Actual native forensic only, no render/save; unchanged no-network and75s cap.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 0 ]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";P="$here/maple_v11_root_profile_diagnostic.py"
plan="$base/maple-v11-structural-scout-v1/visual-plan.json"
master="$base/japanese-maple/native-author-guarded-structural-v11/Japanese-Maple-Structural-V11.blend"
failed="$base/japanese-maple/native-structural-scout-v11/root-adult-matched-v11/native.log"
G="$base/no_network_official_blender_432_exec.py";rt=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64
for f in "$P" "$plan" "$master" "$failed" "$G" "$rt/blender";do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 14710fd36524dbf33828cc1963f853d97bfdbba3ed7cea3a09098af3b2030f4d "$P" \
 aeaefdaae1778052401e187e23d636ae7c793bbc74df951f901f119736a43774 "$plan" \
 e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$master" \
 28dfa9a6222905c823279514cb4be88bf197d002881d3568a77916bcdf0664ea "$failed" \
 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" \
 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender"|sha256sum --strict -c -
python3 -B - "$plan" "$base" "$rt" <<'PY'
import json,hashlib,sys
from pathlib import Path
p,b,r=map(Path,sys.argv[1:]);q=json.loads(p.read_text())
def ck(base,relative,h):
 f=Path(relative);assert not f.is_absolute() and '..' not in f.parts
 u=base/f;assert u.is_file()and not u.is_symlink()and hashlib.file_digest(u.open('rb'),'sha256').hexdigest()==h
for n,h in q['provenance'].items():ck(b,n,h)
for n,h in q['code'].items():ck(p.parent,n,h)
for n,h in q['official_runtime']['oidn'].items():ck(r,n,h)
assert q['source']['native_sha256']=='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54'
PY
test ! -e "$(dirname "$failed")/safe-archive";test "$(find "$(dirname "$failed")" -maxdepth 1 -name '*.png'|wc -l)" = 0
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/japanese-maple/native-v11-root-profile-diagnostic-v1";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 printf '%s %s\n' e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$master" 14710fd36524dbf33828cc1963f853d97bfdbba3ed7cea3a09098af3b2030f4d "$P"|sha256sum --strict -c -
 date -u '+V11 actual near/far terrain native root profile diagnostic %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$plan" "$w/profile-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/profile-proof.json";printf '%s %s\n' e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$master"|sha256sum --strict -c -
sha256sum "$w/profile-proof.json"
