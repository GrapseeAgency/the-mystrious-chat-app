#!/usr/bin/env bash
# One root-assigned structural visual scope. Exact plan SHA argument. Existing approved official resource/network guard.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)";base="$(cd "$here/.." && pwd)"
[ "$base" = /workspace/shared/rare-trees-dec25 ] || exit 30
[ -n "${RARE_NATIVE_SLOT:-}" ] || exit 29
[ "$#" = 2 ] || exit 30
shot="$1";expected_plan="$2";[[ "$expected_plan" =~ ^[a-f0-9]{64}$ ]] || exit 30;P="$here/visual-plan.json"
R="$here/render_e7_matched.py";A="$here/archive_e7_matched.py";G="$base/no_network_official_blender_432_exec.py"
rt="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64"
for f in "$P" "$R" "$A" "$G" "$rt/blender";do [ -f "$f" ]&&[ ! -L "$f" ];done
printf '%s  %s\n' "$expected_plan" "$P" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$G" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" | sha256sum -c -
# Pin every relative input and code byte. Return only fixed relative scope paths.
readarray -t values < <(python3 -B - "$P" "$base" "$rt" "$shot" <<'PY'
from pathlib import Path
import hashlib,json,sys
p,b,r=map(Path,sys.argv[1:4]);shot=sys.argv[4];v=json.loads(p.read_text());h=lambda q:hashlib.file_digest(q.open('rb'),'sha256').hexdigest()
assert v['kind']=='eucalyptus'and shot=='matched-bark-root-f261'and shot in v['shots']
assert v['guard']==dict(one_shot_only=True,no_retry=True,threads=2,max_virtual_bytes=7516192768,wall_seconds_per_slot=120,minimum_host_memavailable_kib=4900000,min_disk_bytes=4000000000,lock_wait_seconds=260)
assert v['settings']['samples']==16 and v['settings']['denoising']=='OPENIMAGEDENOISE CPU'
root='rainbow-eucalyptus/native-structural-scout-e7-matched-composable-v1';assert root==v['output_root']
assert shot=='matched-bark-root-f261'
def ck(base,rel,w):
 q=Path(rel);assert not q.is_absolute() and '..'not in q.parts and '\n'not in rel
 y=base/q;assert y.is_file()and not y.is_symlink()and h(y)==w;return y
for n,w in v['provenance'].items():ck(b,n,w)
for n,w in v['code'].items():ck(p.parent,n,w)
assert set(v['code'])=={'render_e7_matched.py','archive_e7_matched.py','guarded_e7_matched.sh','bind_after_full_acceptance.py'}
for n,w in v['official_runtime']['oidn'].items():ck(r,n,w)
assert(r/'lib/libOpenImageDenoise.so.2').resolve()==r/'lib/libOpenImageDenoise.so.2.3.0'
s=v['source'];m=ck(b,s['native_path'],s['native_sha256']);assert m.stat().st_size==s['native_bytes'] and s['native_path']in v['provenance']
assert s['independent_reopen']in v['provenance'] and s['date261']in v['provenance'] and s['static']in v['provenance'] and s['author']in v['provenance'] and s['native_sha256']=='1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0'
f=json.loads((b/s['independent_reopen']).read_bytes());assert f['complete']and f['mode']=='restore-composable'and f['actual_native_restore']['actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration']
# Revalidate exact same five distinct accepted scopes, never old failed
# restore. Binder performs byte and exact canonical aggregate proofs.
import importlib.util
link=importlib.util.spec_from_file_location('verified_composite_e7_optic_binder',p.parent/'bind_after_full_acceptance.py');bind=importlib.util.module_from_spec(link);link.loader.exec_module(bind)
accepted=json.loads((b/s['acceptance']).read_bytes());author=json.loads((b/s['author']).read_bytes());final,proof=bind.composite(accepted,author);assert final==b/s['independent_reopen'] and all(v['provenance'].get(n)==h for n,h in proof.items())
assert s['native_path']=='rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed/Rainbow-Eucalyptus-Native-E7.blend'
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
 date -u '+official one-shot native readonly E7 matched f261 slot %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s 120s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 --python "$R" -- "$P" "$shot" "$w" >>"$w/native.log" 2>&1
) 9>/tmp/anuxeve-native.lock
! grep -q -Ei 'Error in PyDriver|BPY_driver_exec: restricted|Out of memory|Traceback|Error:|denois.*(not available|unsupported|failed)' "$w/native.log" || { echo 'Native failure; hold, no retry.' >&2;exit 87; }
printf '%s  %s\n' "$expected" "$master"|sha256sum -c -
# Lock released; archive exact actual decoded pixels only, retain private raw evidence.
python3 -B "$A" "$P" "$shot" "$w"
