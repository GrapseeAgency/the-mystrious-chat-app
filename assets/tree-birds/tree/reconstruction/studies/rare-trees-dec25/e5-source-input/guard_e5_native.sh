#!/usr/bin/env bash
# E5 exact source/cache-bound native author and strict independent stock reopen.
# No render, retry, cap change or binary transfer. Root assigns the shared lane.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the existing serial lane.' >&2;exit 29; }
[ "$#" = 2 ] && [ "$1" = eucalyptus ] && [[ "$2" =~ ^[a-f0-9]{64}$ ]] || exit 30
src="$base/rainbow-eucalyptus/revision-e5";expected="$2";g="$base/no_network_native_exec.py"
cache="$base/rainbow-eucalyptus/e5-pure-expectations/source-expectations.json"
for p in "$g" /usr/bin/blender "$cache" "$src/checks/source-checkpoint.json";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
readarray -t data < <(python3 -B - "$src" "$expected" "$cache" <<'PY'
import sys,json,hashlib
from pathlib import Path
r,p=Path(sys.argv[1]),Path(sys.argv[3]);h=lambda q:hashlib.file_digest(q.open('rb'),'sha256').hexdigest()
m=r/'checks/source-checkpoint.json';assert h(m)==sys.argv[2];v=json.loads(m.read_bytes());assert len(v['paths'])==16 and v['parent_source_sha']=='881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83'
for q in v['paths']:
 x=Path(q['path']);assert not x.is_absolute()and '..'not in x.parts
 f=r/x;assert f.is_file()and not f.is_symlink()and f.stat().st_size==q['bytes']and h(f)==q['sha256']
proof=json.loads((r/'checks/structural-source-proof.json').read_bytes());assert proof['all_1328_nonroot_axis_rows_exact'] and proof['all_root_xy_radius_clock_identity_exact'] and proof['unchanged_114_nonroot_proximal_mesh_shapes'] and proof['all_48_original_peel_local_offsets_exact']
assert proof['actual_E4_art_hold_receipt_sha256']=='9645e4525b92276fcf57e6e8661aef0ec88df9effe572f799b449327f403b913'
assert h(r.parent/'native-structural-scout-e4/matched-bark-root-f261/native-exposures.jsonl')==proof['actual_E4_art_hold_receipt_sha256']
assert p.is_file()and not p.is_symlink()and p.stat().st_size==proof['local_expected_cache_bytes']and h(p)==proof['local_expected_cache_sha256']
for name,key in (('phase-primary.raw','local_primary_atlas'),('phase-neighbor.raw','local_neighbor_atlas')):
 f=p.parent/name;assert f.is_file()and not f.is_symlink()and f.stat().st_size==proof[key+'_bytes']and h(f)==proof[key+'_sha256']
a=json.loads(p.read_bytes());assert a['parent_source_manifest']==v['parent_source_sha'] and len(a['branches'])==122
assert a['blueprint']['report']['geometry_sha256']==proof['actual_closed_wood']['geometry_sha256']
assert a['blueprint']['report']['vertices']==22913 and a['blueprint']['report']['faces']==22721
print(proof['local_expected_cache_sha256']);print(proof['actual_closed_wood']['geometry_sha256'])
PY
)
[ "${#data[@]}" = 2 ] || exit 31
cache_sha="${data[0]}";geometry_sha="${data[1]}"
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
work="$base/rainbow-eucalyptus/native-author-guarded-e5";test ! -e "$work"&&test ! -L "$work"
mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
bl="$work/Rainbow-Eucalyptus-Native-E5.blend"
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 printf '%s %s\n' "$cache_sha" "$cache" "$expected" "$src/checks/source-checkpoint.json"|sha256sum -c -
 date -u '+E5 exact cached native author only %FT%TZ'
 runner 120s --background --threads 2 --python-exit-code 17 -P "$src/Source/build_tree.py" -- eucalyptus "$bl" "$cache" "$cache_sha"
) 9>/tmp/anuxeve-native.lock >"$work/author.log" 2>&1
test -s "$bl"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$work/author.log"||exit 87
(
 flock -w 260 9
 date -u '+E5 exact independent stock reopen %FT%TZ'
 runner 75s --background "$bl" --threads 2 --python-exit-code 17 -P "$src/Source/reopen_native.py" -- eucalyptus "$src/checks/wood-genome-final.json" "$work/native-reopen.json" "$cache" "$cache_sha"
) 9>/tmp/anuxeve-native.lock >"$work/reopen.log" 2>&1
test -s "$work/native-reopen.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$work/reopen.log"||exit 87
python3 -B - "$work/native-reopen.json" "$bl" "$geometry_sha" <<'PY'
from pathlib import Path
import sys,hashlib,json
p=Path(sys.argv[2]);a=json.loads(Path(sys.argv[1]).read_bytes());assert a['verified']and a['sha256']==hashlib.file_digest(p.open('rb'),'sha256').hexdigest()and a['persistent_timed_axes']==1336
q=a['bark_ribbon_visibility'];b=q['static_blueprint'];assert b['geometry_sha256']==sys.argv[3] and b['actual_peeling_mesh_count']==48 and b['actual_integrated_root_plate']['closed_oriented_actual_whole_bole_skin']
assert q['actual_replacement_proximal_tubes']==122 and q['actual_closed_native_mesh'] and len([v for v in q['native_time_observations']if 'E5_actual_connected_root_plate'in v])==4
PY
sha256sum "$bl" "$work/native-reopen.json" "$src/checks/source-checkpoint.json" >"$work/EXACT_OUTPUTS.sha256"
cat "$work/EXACT_OUTPUTS.sha256"
