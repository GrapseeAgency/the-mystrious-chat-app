#!/usr/bin/env bash
# One root-assigned E2 native visual scope only. Same official runtime, raster neutralizer and old cap. No retry.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"; base="$(cd "$here/.." && pwd)"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'Root must assign one exact native slot';exit 29; }
[ "$#" = 1 ] || exit 30
shot="$1"; P="$here/visual-plan.json"; R="$here/render_e2_native_scout.py"; A="$here/archive_e2_native_scout.py"
V="$here/verify_e2_portable_geometry.py"; F="$here/structural_close_framing_portable.py"
G="$base/no_network_official_blender_432_exec.py"; safe="$base/eucalyptus-d-grounded-film-first-v1/safe_native_png.py"
master="$base/rainbow-eucalyptus/clean-derivative-e2/Rainbow-Eucalyptus-Native-E2.blend"
rt="$(cd "$base/../magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64" && pwd)"
expected=b70a96de85a043d8ef655b773ed42ebc6c1259adba78b00a3ab7d7ec2611173b
for f in "$P" "$R" "$A" "$V" "$F" "$G" "$safe" "$master" "$rt/blender";do [ -f "$f" ]&&[ ! -L "$f" ];done
printf '%s  %s\n' 2b8b58e560e6cefa2b8e1b1aab1073fb659387673129bd840856bb0094c64f16 "$P" 7e80ad7fb445474b882912017a2d6e45b3ccdcf062af7c089e5395bce8746aa1 "$R" 13afa4299ca16dab77e6e80b1a40aea04a6f8889ead9cd6ae1e5c8199667e37c "$A" e2f8bf2dd16c6272742b5d1923155443c84872010a358010c2f9e043fb607ec8 "$V" bd636bc8dc12916bcdd62019162728bdc0271cd308f24ba50338922bb94a8a43 "$F" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" 62540db74358b35f309fe482b312f3aabd97227b8ca94632120982a4f6dc9941 "$safe" "$expected" "$master" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" | sha256sum -c -
python3 -B - "$P" "$base" "$rt" "$shot" <<'PY'
import hashlib,json,sys
from pathlib import Path
p,base,rt=map(Path,sys.argv[1:4]);shot=sys.argv[4];a=json.loads(p.read_text());sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
assert shot in a['shots'] and a['guard']['one_shot_only'] and a['guard']['no_retries']
assert a['guard']['threads']==2 and a['guard']['wall_seconds_per_slot']==120 and a['guard']['max_virtual_bytes']==7516192768
for rel,h in a['official_runtime']['oidn'].items():
 q=rt/rel;assert q.is_file()and not q.is_symlink()and sha(q)==h
assert (rt/'lib/libOpenImageDenoise.so.2').resolve()==rt/'lib/libOpenImageDenoise.so.2.3.0'
for rel,h in a['provenance'].items():
 q=base/rel;assert q.is_file()and not q.is_symlink()and sha(q)==h
m=base/a['source']['source_manifest_path'];assert m.is_file()and not m.is_symlink()and sha(m)==a['source']['source_manifest_sha256']
closure=json.loads(m.read_text());assert len(closure['paths'])==10
for row in closure['paths']:
 q=m.parent.parent/row['path'];assert q.is_file()and not q.is_symlink()and q.stat().st_size==row['bytes']and sha(q)==row['sha256']
q=base/a['portable_validation']['prior_failed_scope'];assert q.is_file()and not q.is_symlink()and sha(q)==a['portable_validation']['prior_failed_log_sha256']
assert sha(p.parent/'verify_e2_portable_geometry.py')==a['portable_validation']['verifier_sha256'] and sha(p.parent/'structural_close_framing_portable.py')==a['portable_validation']['camera_sha256']
print('Exact E2 native source/runtime/provenance, preserved failure and one shot verified:',shot)
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 4000000000 ]
root="$base/rainbow-eucalyptus/native-structural-scout-e2-portable-v2"
if [ ! -e "$root" ];then mkdir -m700 "$root";fi
[ -d "$root" ]&&[ ! -L "$root" ]
w="$root/$shot";[ ! -e "$w" ]&&[ ! -L "$w" ]
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+official one-shot E2 native readonly slot %FT%TZ'
 /usr/bin/timeout --kill-after=9s 120s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 --python "$R" -- "$P" "$shot" "$w"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -q -Ei 'Error in PyDriver|BPY_driver_exec: restricted|Out of memory|Traceback|Error:|denois.*(not available|unsupported|failed)' "$w/native.log" || { echo 'Native failure; source scope held. No retry.' >&2;exit 87; }
printf '%s  %s\n' "$expected" "$master" | sha256sum -c -
# Lock has released; exact previously approved pixel/metadata routine now runs off the native lane.
python3 -B "$A" "$P" "$shot" "$w"
