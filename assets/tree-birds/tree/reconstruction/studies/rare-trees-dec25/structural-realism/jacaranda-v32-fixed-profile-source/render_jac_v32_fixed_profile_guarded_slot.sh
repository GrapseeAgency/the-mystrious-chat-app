#!/bin/bash
# One actual V3.2 exact fixed whole-profile native still; not a film chunk.
set -euo pipefail
umask 077
test "$#" -eq 3
shot="$1";frame="$2";plan_sha="$3"
case "$shot:$frame" in first-decline:451|first-decline:462|first-decline:474|second-decline:702|second-decline:726|second-decline:774|first-crop:510|first-crop:594|first-crop:774) ;; *)exit 64;;esac
[[ "$plan_sha" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v32-first-life-capsule-clean-native-source";s=cerrado-jacaranda-native-v32-first-life-capsules
master="$clean/$s.blend";author="$clean/$s.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
leaf="$clean/independent-stock-v32-leaf-wood-attempt1/native-v32-leaf-wood-reopen.json"
crop="$clean/independent-stock-v32-crop-attempt1/native-v32-crop-reopen.json"
plan="$clean/actual-fixed-profile-$shot-attempt1/actual-fixed-profile-plan.json"
array="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
source="$work/render_jac_v32_fixed_profile.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
stem="$(printf '%s-f%04d' "$shot" "$frame")";out="$clean/native-fixed-$stem-attempt1"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$leaf" "$crop" "$plan" "$array" "$source" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d' "$master" \
 '5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b' "$author" \
 '3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658' "$identity" \
 'cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6' "$leaf" \
 '4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e' "$crop" \
 "$plan_sha" "$plan" \
 '1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849' "$array" \
 '5a74f13e2b949f2f27e85a793e189ddd3083fbb9b61dd5d0e70f9229e6a8a595' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
 /usr/bin/python3 -B - "$plan" "$shot" "$frame" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text())
assert r['shot']==sys.argv[2]and int(sys.argv[3])in r['source_dates']
assert r['native_source_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['actual_common_whole_plant_bbox_with_margin'] and r['no_original_native_scene_camera_modified_or_saved']
assert r['fixed_camera']['portrait_dimensions']==[360,612]and not r['fixed_camera']['dof']
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no Jac V3.2 fixed profile image';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config" "$out/frames"
 trap 'date -u "+Jac V3.2 fixed profile render lane released %FT%TZ"' EXIT
 date -u '+Jac V3.2 fixed profile render lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$shot" "$frame" "$plan" "$plan_sha" "$array" "$out/frames"
 } >"$out/render.log" 2>&1
 test -s "$out/frames/$stem.png";test -s "$out/frames/$stem.json";test -s "$out/frames/$stem-source-geometry.json"
 verify
 /usr/bin/python3 -B - "$out/frames" "$stem" "$shot" "$frame" "$plan_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);s=sys.argv[2];r=json.loads((p/(s+'.json')).read_text());g=p/(s+'-source-geometry.json');q=json.loads(g.read_text());raw=p/(s+'.png')
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert r['native_source_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['shot']==sys.argv[3] and r['native_source_frame']==int(sys.argv[4])and r['actual_fixed_profile_plan_sha256']==sys.argv[5]
assert r['raw_native_png_sha256']==h(raw)and r['actual_geometry_receipt_sha256']==h(g)
assert r['source_objects_retained']==9914 and r['source_actor_omissions']==0 and not r['source_mesh_or_actor_assignments_changed']and not r['source_scene_saved']
assert r['dimensions']==[360,612]and r['samples']==16 and r['native_denoising']=='OPENIMAGEDENOISE'
assert q['actual_tracked_source_actors']==9894 and q['actual_native_shared_leaf_donor_count']==7 and q['actual_full_source_plan_gate_counts_reproduced']
assert q['actual_native_supported_parent_max_gap_m']<.0015 and q['actual_native_visible_organ_seat_max_residual_m']<.0001
PY
 sha256sum "$out/frames/$stem.png" "$out/frames/$stem.json" "$out/frames/$stem-source-geometry.json"
) 9<>"$lock"
