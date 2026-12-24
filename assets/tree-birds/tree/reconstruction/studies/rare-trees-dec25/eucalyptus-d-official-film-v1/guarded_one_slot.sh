#!/usr/bin/env bash
# One root-granted official native scope only. No automatically chained retry or full-film loop.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"; base="$(cd "$here/.." && pwd)"
mode="${1-}"; start="${2-}"; count="${3-}"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'Root must assign exact native slot';exit 29; }
case "$mode" in scout|film) ;; *) exit 30;; esac
[[ "$start" =~ ^[0-9]{1,3}$ && "$count" =~ ^[12]$ ]] || exit 30
P="$here/film-plan.json"; R="$here/render_native_oidn.py"; G="$base/no_network_official_blender_432_exec.py"
master="$base/rainbow-eucalyptus/clean-derivative-d/Rainbow-Eucalyptus-Native-D.blend"
rt="$(cd "$base/../magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64" && pwd)"
for f in "$P" "$R" "$G" "$master" "$rt/blender" "$here/safe_native_png.py" "$here/archive_native_slot.py"; do [ -f "$f" ]&&[ ! -L "$f" ];done
printf '%s  %s\n' 93b037ddaf4027dccf1feda0e77f534a34eada303c03eb923d084f468259b4aa "$P" 4eb5624ea764f07ce7641a0c3987a337b1e2ac4f342fe9513ca74092899e0659 "$R" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" 73311e28831b5c2ac186dde7a24f0e3ad1bad6d3a17cf81bde415e62abdc5c75 "$master" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" 62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941 "$here/safe_native_png.py" 47477eadf99a1ab453b118b4724847b727f91b01c1a6c4f81d1d70dc65e3e7f7 "$here/archive_native_slot.py" | sha256sum -c -
root="$base/rainbow-eucalyptus/native-official-film-d-v1"
python3 -B - "$P" "$root" "$rt" "$mode" "$start" "$count" "${RARE_FILM_APPROVAL_SHA:-}" <<'PY'
import hashlib,json,sys
from pathlib import Path
p,root,rt=map(Path,sys.argv[1:4]);mode,start,count,ap=sys.argv[4:];start=int(start);count=int(count);a=json.loads(p.read_text());sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
for rel,h in a['official_runtime']['oidn'].items():q=rt/rel;assert q.is_file() and not q.is_symlink() and sha(q)==h
assert (rt/'lib/libOpenImageDenoise.so.2').resolve()==rt/'lib/libOpenImageDenoise.so.2.3.0'
for rel,h in a['provenance'].items():q=p.parent/'provenance'/rel;assert q.is_file() and not q.is_symlink() and sha(q)==h
if mode=='scout':assert start in a['scout']['frames'] and count==1
else:
 assert mode=='film'and 1<=count<=a['guard']['film_max_frames_per_slot']and 0<=start<start+count<=len(a['film']['frame_map'])
 assert len(ap)==64, 'Actual official scout approvals required first'
 r=root/'official-scout-approval.json';assert r.is_file()and not r.is_symlink()and sha(r)==ap;q=json.loads(r.read_text());assert q['approved'] is True and q['plan_sha256']==sha(p)and q['source_clean_sha256']==a['source']['native_sha256']
 assert set(q['official_scout_archive_receipts'])==set(str(f)for f in a['scout']['frames'])
 for f in a['scout']['frames']:
  r=root/f'scout-{f:04d}-0001'/'safe-archive/archive-receipt.json';assert r.is_file()and sha(r)==q['official_scout_archive_receipts'][str(f)];x=json.loads(r.read_text());assert x['mode']=='scout'and x['source_frames']==[f]and x['plan_sha256']==sha(p)and x['all_rgb_pixels_identical']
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
