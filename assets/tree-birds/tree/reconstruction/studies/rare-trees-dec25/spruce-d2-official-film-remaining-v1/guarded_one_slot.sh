#!/usr/bin/env bash
# One root-granted official native scope only. No automatically chained retry or full-film loop.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"; base="$(cd "$here/.." && pwd)"
mode="${1-}"; start="${2-}"; count="${3-}"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'Root must assign exact native slot';exit 29; }
[ "$mode" = film ] || exit 30
[[ "$start" =~ ^[0-9]{1,3}$ && "$count" =~ ^[12]$ ]] || exit 30
P="$here/film-plan.json"; R="$here/render_native_oidn.py"; G="$base/no_network_official_blender_432_exec.py"
master="$base/colorado-blue-spruce/clean-derivative-d2/Colorado-Blue-Spruce-Native-D2.blend"
rt="$(cd "$base/../magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64" && pwd)"
for f in "$P" "$R" "$G" "$master" "$rt/blender" "$here/safe_native_png.py" "$here/archive_native_slot.py"; do [ -f "$f" ]&&[ ! -L "$f" ];done
printf '%s  %s\n' b509049002d59cecdd1176f33bd8c068470b505add9c5fd2e49ab4bba636b8ea "$P" 8ffd20527d0aea2cd39211c3e088fb9adef9efff8ac2cd6f5b59fd12e4058688 "$R" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" 0c02dab1268b74f6357539c4386ab360b25f5194085118c8324c29fb0d87a683 "$master" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" 62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941 "$here/safe_native_png.py" d6dea0f21f798a940cc1a8573e351ff02f80556ab424d903ccefeccb0208c85a "$here/archive_native_slot.py" | sha256sum -c -
root="$base/colorado-blue-spruce/native-official-film-remaining-d2-v1"
exec 9>/tmp/anuxeve-native.lock
flock -w 260 9
python3 -B - "$P" "$root" "$rt" "$mode" "$start" "$count" "${RARE_FILM_APPROVAL_SHA:-}" <<'PY'
import hashlib,json,sys,re
from pathlib import Path
p,root,rt=map(Path,sys.argv[1:4]);mode,start,count,ap=sys.argv[4:];start=int(start);count=int(count);a=json.loads(p.read_text());sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
for rel,h in a['official_runtime']['oidn'].items():q=rt/rel;assert q.is_file() and not q.is_symlink() and sha(q)==h
assert (rt/'lib/libOpenImageDenoise.so.2').resolve()==rt/'lib/libOpenImageDenoise.so.2.3.0'
for rel,h in a['provenance'].items():q=p.parent/'provenance'/rel;assert q.is_file() and not q.is_symlink() and sha(q)==h
assert mode=='film' and 1<=count<=2 and 0<=start<start+count<=336 and 203 not in range(start,start+count)
M=a['film']['frame_map'];assert len(M)==len(set(M))==336 and M[203]==423 and hashlib.sha256(json.dumps(M,separators=(',',':')).encode()).hexdigest()==a['film']['canonical_map_sha256']
if root.exists():
 assert root.is_dir() and not root.is_symlink()
 for d in root.iterdir():
  m=re.fullmatch(r'film-(\d{4})-(\d{4})',d.name);assert m and d.is_dir() and not d.is_symlink(),d.name
  a0,n=map(int,m.groups());assert 1<=n<=2 and 0<=a0<a0+n<=336 and 203 not in range(a0,a0+n)
  assert not set(range(start,start+count)).intersection(range(a0,a0+n)), 'Overlap with already attempted native indices'

print('Exact plan/runtime/provenance and scope verified')
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 4000000000 ]
if [ ! -e "$root" ];then mkdir -m700 "$root";fi
[ -d "$root" ]&&[ ! -L "$root" ]
printf -v w '%s/%s-%04d-%04d' "$root" "$mode" "$((10#$start))" "$((10#$count))"
[ ! -e "$w" ];mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+official native readonly slot %FT%TZ'
 /usr/bin/timeout --kill-after=9s 120s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 --python "$R" -- "$P" "$mode" "$start" "$count" "$w"
) >"$w/native.log" 2>&1
! grep -q -Ei 'Error in PyDriver|BPY_driver_exec: restricted|Out of memory|Traceback|Error:|denois.*(not available|unsupported|failed)' "$w/native.log" || { echo 'Native failure; exact source held. No retry.' >&2; exit 87; }
printf '%s  %s\n' 0c02dab1268b74f6357539c4386ab360b25f5194085118c8324c29fb0d87a683 "$master" | sha256sum -c -
# Heavy native lane is now released. The safe archive is independent, no raw metadata is published.
python3 -B "$here/archive_native_slot.py" "$P" "$w"
