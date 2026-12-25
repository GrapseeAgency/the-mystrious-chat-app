#!/usr/bin/env bash
# D6 exact additive early single-needle author plus two independent bounded
# proofs. Preserve locked original source. No render, transfer, retry/cap change.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign this exact native sequence.' >&2;exit 29; }
[ "$#" = 2 ] && [ "$1" = spruce ] && [[ "$2" =~ ^[a-f0-9]{64}$ ]] || exit 30
src="$base/colorado-blue-spruce/revision-d6";expected="$2";g="$base/no_network_native_exec.py"
old="$base/colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1"
cache="$old/source-expectations.json";prior="$old/reopen-clean.json"
oldsrc="$base/structural-realism/d51-clean-cached-verifier-v1"
baseverify="$oldsrc/reopen_d51_cached.py";basehelper="$oldsrc/verify_d51_cached.py"
genome="$src/checks/wood-genome-final.json";jp="$src/checks/juvenile-source-proof.json"
for p in "$g" /usr/bin/blender "$cache" "$prior" "$baseverify" "$basehelper" "$genome" "$jp" "$src/checks/source-checkpoint.json";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender 8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801 "$cache" 93af14f3dd5303cf39d8fef2c88fb89c2acbac4d351defa320e859f8cb553c9d "$prior" cd81559a75adf2015679065ceb6a8a68451d7a509560d939cc09f939a16cd5fb "$baseverify" 6bbec7e6c22d88234a780a4de3fd9557b08bed1e69d6d58f7a6fdaaa677a1e78 "$basehelper" | sha256sum -c -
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
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/colorado-blue-spruce/native-author-guarded-d6";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
bl="$w/Colorado-Blue-Spruce-Native-D6.blend"
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+D6 native author-only %FT%TZ'
 runner 120s --background --threads 2 --python-exit-code 17 -P "$src/Source/build_tree.py" -- spruce "$bl"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$bl"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/author.log"||exit 87
master_sha="$(sha256sum "$bl"|cut -d' ' -f1)"
(
 flock -w 260 9
 date -u '+D6 exact original-material/old-crown strict base readback %FT%TZ'
 runner 75s --background "$bl" --threads 2 --python-exit-code 17 -P "$baseverify" -- spruce "$genome" "$w/native-reopen-base.json" "$cache"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-base.log" 2>&1
test -s "$w/native-reopen-base.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-base.log"||exit 87
python3 -B - "$prior" "$w/native-reopen-base.json" "$master_sha" "$n_seats" <<'PY'
import sys,json
a,b=[json.load(open(x))for x in sys.argv[1:3]];assert b['verified']and b['sha256']==sys.argv[3] and b['stored_organ_seats']==int(sys.argv[4])
assert b['native_scene'].startswith('Colorado Blue Spruce D6')
ignore=('native_scene','sha256','exact_bytes','stored_organ_seats')
assert {k:v for k,v in a.items()if k not in ignore}=={k:v for k,v in b.items()if k not in ignore}
PY
(
 flock -w 260 9
 printf '%s %s\n' "$master_sha" "$bl" "$jp_sha" "$jp"|sha256sum -c -
 date -u '+D6 distinct actual juvenile realized needle surface proof %FT%TZ'
 runner 75s --background "$bl" --threads 2 --python-exit-code 17 -P "$src/Source/verify_juvenile_native.py" -- "$master_sha" "$jp" "$jp_sha" "$w/juvenile-native-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-juvenile.log" 2>&1
test -s "$w/juvenile-native-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-juvenile.log"||exit 87
printf '%s %s\n' "$master_sha" "$bl"|sha256sum -c -
sha256sum "$bl" "$w/native-reopen-base.json" "$w/juvenile-native-proof.json" "$src/checks/source-checkpoint.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
