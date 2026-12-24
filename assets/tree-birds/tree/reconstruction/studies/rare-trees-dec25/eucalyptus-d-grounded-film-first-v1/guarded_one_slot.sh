#!/usr/bin/env bash
# One root-granted official native scope only. No automatically chained retry or full-film loop.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"; base="$(cd "$here/.." && pwd)"
mode="${1-}"; start="${2-}"; count="${3-}"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'Root must assign exact native slot';exit 29; }
[ "$mode" = film ] && [ "$start" = 203 ] && [ "$count" = 1 ] || exit 30
[[ "$start" =~ ^[0-9]{1,3}$ && "$count" =~ ^[12]$ ]] || exit 30
P="$here/film-plan.json"; R="$here/render_native_oidn.py"; G="$base/no_network_official_blender_432_exec.py"
master="$base/rainbow-eucalyptus/clean-derivative-d/Rainbow-Eucalyptus-Native-D.blend"
rt="$(cd "$base/../magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64" && pwd)"
for f in "$P" "$R" "$G" "$master" "$rt/blender" "$here/safe_native_png.py" "$here/archive_native_slot.py"; do [ -f "$f" ]&&[ ! -L "$f" ];done
printf '%s  %s\n' c9ebc5ebb2d5480b78b6209a3bc8aece7995a5f4b7c9f08cd3bcabdca24fe0f5 "$P" a3cff80533e4c180690e8ed46c5f6b9f0dc48fc1ed11589f02674262acbe9943 "$R" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" 73311e28831b5c2ac186dde7a24f0e3ad1bad6d3a17cf81bde415e62abdc5c75 "$master" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" 62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941 "$here/safe_native_png.py" 0f3f96fbf8950c98229632615fbd37b8bed6320686d340059430384c3da4f904 "$here/archive_native_slot.py" | sha256sum -c -
root="$base/rainbow-eucalyptus/native-grounded-film-first-d-v1"
python3 -B - "$P" "$root" "$rt" "$mode" "$start" "$count" "${RARE_FILM_APPROVAL_SHA:-}" <<'PY'
import hashlib,json,sys
from pathlib import Path
p,root,rt=map(Path,sys.argv[1:4]);mode,start,count,ap=sys.argv[4:];start=int(start);count=int(count);a=json.loads(p.read_text());sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
for rel,h in a['official_runtime']['oidn'].items():q=rt/rel;assert q.is_file() and not q.is_symlink() and sha(q)==h
assert (rt/'lib/libOpenImageDenoise.so.2').resolve()==rt/'lib/libOpenImageDenoise.so.2.3.0'
for rel,h in a['provenance'].items():q=p.parent/'provenance'/rel;assert q.is_file() and not q.is_symlink() and sha(q)==h
assert mode=='film' and start==203 and count==1 and a['film']['frame_map'][start]==423
print('Exact plan/runtime/provenance and scope verified')
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 4000000000 ]
if [ ! -e "$root" ];then mkdir -m700 "$root";fi
[ -d "$root" ]&&[ ! -L "$root" ]
printf -v w '%s/%s-%04d-%04d' "$root" "$mode" "$((10#$start))" "$((10#$count))"
[ ! -e "$w" ];mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+official native readonly slot %FT%TZ'
 /usr/bin/timeout --kill-after=9s 120s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 --python "$R" -- "$P" "$mode" "$start" "$count" "$w"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -q -Ei 'Error in PyDriver|BPY_driver_exec: restricted|Out of memory|Traceback|Error:|denois.*(not available|unsupported|failed)' "$w/native.log" || { echo 'Native failure; exact source held. No retry.' >&2; exit 87; }
printf '%s  %s\n' 73311e28831b5c2ac186dde7a24f0e3ad1bad6d3a17cf81bde415e62abdc5c75 "$master" | sha256sum -c -
# Heavy native lane is now released. The safe archive is independent, no raw metadata is published.
python3 -B "$here/archive_native_slot.py" "$P" "$w"
