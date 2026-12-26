#!/usr/bin/env bash
# One root-assigned structural visual scope. Exact plan SHA argument. Existing approved official resource/network guard.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)";base="$(cd "$here/.." && pwd)"
[ "$base" = /workspace/shared/rare-trees-dec25 ] || exit 30
[ -n "${RARE_NATIVE_SLOT:-}" ] || exit 29
[ "$#" = 2 ] || exit 30
shot="$1";expected_plan="$2";[[ "$expected_plan" =~ ^[a-f0-9]{64}$ ]] || exit 30;P="$here/visual-plan.json"
R="$here/render_structural_scout.py";A="$here/archive_structural_scout.py";G="$base/no_network_official_blender_432_exec.py"
rt="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64"
for f in "$P" "$R" "$A" "$G" "$rt/blender";do [ -f "$f" ]&&[ ! -L "$f" ];done
printf '%s  %s\n' "$expected_plan" "$P" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" | sha256sum -c -
# Pin every relative input and code byte. Return only fixed relative scope paths.
readarray -t values < <(python3 -B - "$P" "$base" "$rt" "$shot" <<'PY'
from pathlib import Path
import hashlib,json,sys
p,b,r=map(Path,sys.argv[1:4]);shot=sys.argv[4];v=json.loads(p.read_text());h=lambda q:hashlib.file_digest(q.open('rb'),'sha256').hexdigest()
assert v['kind']=='spruce'and shot=='young-interwhorl-taper-early-d10-f43'and shot in v['shots']
assert v['guard']==dict(one_shot_only=True,no_retry=True,threads=2,max_virtual_bytes=7516192768,wall_seconds_per_slot=120,minimum_host_memavailable_kib=4900000,min_disk_bytes=4000000000,lock_wait_seconds=260)
assert v['settings']['samples']==8 and v['settings']['prior_same_lens_16spp']==16 and not v['actual_complete_D10_independent_source_acceptance'] and v['settings']['denoising']=='OPENIMAGEDENOISE CPU'
root='colorado-blue-spruce/native-structural-scout-d10-early-targeted-v1';assert root==v['output_root']
assert shot=='young-interwhorl-taper-early-d10-f43'
def ck(base,rel,w):
 q=Path(rel);assert not q.is_absolute() and '..'not in q.parts and '\n'not in rel
 y=base/q;assert y.is_file()and not y.is_symlink()and h(y)==w;return y
for n,w in v['provenance'].items():ck(b,n,w)
for n,w in v['code'].items():ck(p.parent,n,w)
assert set(v['code'])=={'render_structural_scout.py','archive_structural_scout.py','guarded_structural_scout.sh','spruce_d10_optical_gate.py','bind_early_targeted_acceptance.py'}
for n,w in v['official_runtime']['oidn'].items():ck(r,n,w)
assert(r/'lib/libOpenImageDenoise.so.2').resolve()==r/'lib/libOpenImageDenoise.so.2.3.0'
s=v['source'];m=ck(b,s['native_path'],s['native_sha256']);assert m.stat().st_size==s['native_bytes'] and s['native_path']in v['provenance']
assert all(s[k] in v['provenance']for k in ('independent_reopen','author','d9_actual_reference','material_diagnostic')) and all(p in v['provenance']for p in s['proof_paths'].values()) and set(s['proof_paths'])=={'local-source','f43-physical','f43-original-needles'}
assert s['native_path']=='colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1/Colorado-Blue-Spruce-Native-D10.blend'
assert v['official_runtime']['binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
print(str(m));print(s['native_sha256']);print(str(b/root))
PY
)
[ "${#values[@]}" = 3 ] || exit 31
master="${values[0]}";expected="${values[1]}";root="${values[2]}"
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 4000000000 ]
w="$root/$shot"
(
 flock -w 260 9
 if [ ! -e "$root" ];then mkdir -m700 "$root";fi
 [ -d "$root" ]&&[ ! -L "$root" ]&&[ ! -e "$w" ]&&[ ! -L "$w" ]
 mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 printf '%s  %s\n' "$expected_plan" "$P" "$expected" "$master"|sha256sum -c -
 date -u '+official one-shot native readonly D10 whole juvenile slot %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s 120s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 --python "$R" -- "$P" "$shot" "$w" >>"$w/native.log" 2>&1
) 9>/tmp/anuxeve-native.lock
! grep -q -Ei 'Error in PyDriver|BPY_driver_exec: restricted|Out of memory|Traceback|Error:|denois.*(not available|unsupported|failed)' "$w/native.log" || { echo 'Native failure; hold, no retry.' >&2;exit 87; }
printf '%s  %s\n' "$expected" "$master"|sha256sum -c -
# Lock released; archive exact actual decoded pixels only, retain private raw evidence.
python3 -B "$A" "$P" "$shot" "$w"
