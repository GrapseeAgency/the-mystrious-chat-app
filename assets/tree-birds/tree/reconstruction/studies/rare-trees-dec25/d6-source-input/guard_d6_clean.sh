#!/usr/bin/env bash
# D6 exact already-authored neutral local derivative independent full and juvenile checks.
# Same existing guards/caps and native verification. No author, render, transfer or retry.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign this exact native sequence.' >&2;exit 29; }
[ "$#" = 1 ] && [[ "$1" =~ ^[a-f0-9]{64}$ ]] || exit 30
metadata_sha="$1"
src="$base/colorado-blue-spruce/revision-d6";expected=4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794;g="$base/no_network_native_exec.py"
old="$base/colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1"
cache="$old/source-expectations.json";prior="$base/colorado-blue-spruce/native-author-guarded-d6/native-reopen-base.json"
prior_juvenile="$base/colorado-blue-spruce/native-author-guarded-d6/juvenile-native-proof.json"
orig="$base/colorado-blue-spruce/native-author-guarded-d6/Colorado-Blue-Spruce-Native-D6.blend"
clean="$base/colorado-blue-spruce/native-author-d6-neutral/Colorado-Blue-Spruce-Native-D6.blend"
metadata="$base/colorado-blue-spruce/native-author-d6-neutral/metadata-only.json"
oldsrc="$base/structural-realism/d51-clean-cached-verifier-v1"
baseverify="$oldsrc/reopen_d51_cached.py";basehelper="$oldsrc/verify_d51_cached.py"
genome="$src/checks/wood-genome-final.json";jp="$src/checks/juvenile-source-proof.json"
for p in "$g" /usr/bin/blender "$cache" "$prior" "$prior_juvenile" "$orig" "$clean" "$metadata" "$baseverify" "$basehelper" "$genome" "$jp" "$src/checks/source-checkpoint.json";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender 8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801 "$cache" abc2627d53bb22b0ed1caad7f3d87f798cc7ecf6ae80859f56d9c4e3ecd61e5e "$prior" fb44ab977cd361162bcf00f784266730e4a10f600df83688813f090d6e84b23d "$prior_juvenile" 83985f82d1e06d9f5b0431c7dd8d0c5e991bbd4fe65f3cd0188a5dee384ffef6 "$orig" 75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c "$clean" "$metadata_sha" "$metadata" cd81559a75adf2015679065ceb6a8a68451d7a509560d939cc09f939a16cd5fb "$baseverify" 6bbec7e6c22d88234a780a4de3fd9557b08bed1e69d6d58f7a6fdaaa677a1e78 "$basehelper" | sha256sum -c -
readarray -t data < <(python3 -B - "$src" "$expected" <<'PY'
from pathlib import Path
import sys,hashlib,json
r=Path(sys.argv[1]);h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();m=r/'checks/source-checkpoint.json';assert h(m)==sys.argv[2]
z=json.loads(m.read_bytes());assert len(z['paths'])==15 and z['parent_source_sha']=='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98'
for q in z['paths']:
 k=Path(q['path']);assert not k.is_absolute()and '..'not in k.parts
 y=r/k;assert y.is_file()and not y.is_symlink()and y.stat().st_size==q['bytes']and h(y)==q['sha256']
p=r/'checks/juvenile-source-proof.json';q=json.loads(p.read_bytes());assert q['actual_old_3110_axis_source_rows_exact']and q['actual_old_root_and_terrain_geometry_exact']and q['actual_old_5488_linked_distal_sites_unchanged']and q['all_original_later_direct_organs_rng_path_preserved']
assert q['juvenile_actual_source_proof']['source_sites_sha256']=='69530a8f5e44fcb30b957c9246d23e3eee559a5b0a6910e78141fc37cb84bff4'and q['new_selected_direct_count']==744
print(h(p));print(q['expected_native_stored_organ_seats'])
PY
)
[ "${#data[@]}" = 2 ] || exit 31
jp_sha="${data[0]}";n_seats="${data[1]}"
python3 -B - "$metadata" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]))
assert q['source_sha256']=='83985f82d1e06d9f5b0431c7dd8d0c5e991bbd4fe65f3cd0188a5dee384ffef6'and q['source_bytes']==24273514
assert q['target_sha256']=='75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c'and q['target_bytes']==24272503
assert q['source_decoded_sha256']=='8321c734e098170b41b86f9e39e129930ec7b537d1c675bb32bec7154cf73d18' and q['target_decoded_sha256']=='3633cdeddabd8567c77b88141ff45920a6ab084a37e0386b9df92704717baf70'
assert q['source_decoded_bytes']==q['target_decoded_bytes']==290233221 and q['different_decoded_bytes']==84
assert q['all_other_decoded_bytes_equal'] and q['all_other_151_compressed_frames_equal'] and q['recognized_private_path_markers_remaining']==0 and q['unchanged_generic_scene_factory_render_path'] and q['original_verified_unchanged']
assert q['sdna_verified']['field']=='dir[1090]'and q['sdna_verified']['decoded_file_byte_offset']==171624
PY
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/colorado-blue-spruce/native-reopen-clean-d6";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
bl="$clean"
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
master_sha=75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c
(
 flock -w 260 9
 date -u '+D6 exact neutral clean strict base readback %FT%TZ'
 runner 75s --background "$bl" --threads 2 --python-exit-code 17 -P "$baseverify" -- spruce "$genome" "$w/native-reopen-base.json" "$cache"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-base.log" 2>&1
test -s "$w/native-reopen-base.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-base.log"||exit 87
python3 -B - "$prior" "$w/native-reopen-base.json" "$master_sha" "$n_seats" <<'PY'
import sys,json
a,b=[json.load(open(x))for x in sys.argv[1:3]];assert b['verified']and b['sha256']==sys.argv[3] and b['stored_organ_seats']==int(sys.argv[4])
assert b['native_scene'].startswith('Colorado Blue Spruce D6')
ignore=('sha256','exact_bytes')
assert {k:v for k,v in a.items()if k not in ignore}=={k:v for k,v in b.items()if k not in ignore}
PY
(
 flock -w 260 9
 printf '%s %s\n' "$master_sha" "$bl" "$jp_sha" "$jp"|sha256sum -c -
 date -u '+D6 exact neutral clean focused juvenile realized needle surface proof %FT%TZ'
 runner 75s --background "$bl" --threads 2 --python-exit-code 17 -P "$src/Source/verify_juvenile_native.py" -- "$master_sha" "$jp" "$jp_sha" "$w/juvenile-native-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-juvenile.log" 2>&1
test -s "$w/juvenile-native-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-juvenile.log"||exit 87
printf '%s %s\n' "$master_sha" "$bl"|sha256sum -c -
python3 -B - "$prior_juvenile" "$w/juvenile-native-proof.json" "$master_sha" <<'PY'
import json,sys
a,b=[json.load(open(x))for x in sys.argv[1:3]]
assert b["verified"]and b["native_sha256"]==sys.argv[3] and b["native_bytes"]==24272503
ignore=("native_sha256","native_bytes")
assert {k:v for k,v in a.items()if k not in ignore}=={k:v for k,v in b.items()if k not in ignore}
PY
sha256sum "$bl" "$metadata" "$w/native-reopen-base.json" "$w/juvenile-native-proof.json" "$src/checks/source-checkpoint.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
