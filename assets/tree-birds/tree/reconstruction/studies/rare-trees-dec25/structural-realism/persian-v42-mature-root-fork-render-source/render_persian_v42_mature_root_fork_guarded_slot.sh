#!/bin/bash
# Future one actual fixed-camera Persian V4.2 mature root/bark/fork diagnostic native still.
# Exact actual camera-only plan hash required; fresh slot, no source save.
set -euo pipefail
umask 077
test "$#" -eq 3
shot="$1";frame="$2";plan_sha="$3"
case "$shot:$frame" in root-overview:605|root-bark:605|major-union:738) ;; *) exit 64;; esac
[[ "$plan_sha" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v42-supported-emergence-clean-native-source"
master="$clean/persian-silk-tree-native-v42-supported-emergence.blend"
author="${master%.blend}.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v42-keys-attempt1/native-v42-keys-reopen.json"
young="$clean/independent-stock-v42-young-attempt1/native-v42-young-reopen.json"
emergence="$clean/independent-stock-v42-emergence-attempt1/native-v42-emergence-reopen.json"
season="$clean/independent-stock-v42-season-attempt1/native-v42-season-reopen.json"
plan="$clean/camera-plan-$shot-attempt1/actual-camera-plan.json"
camera="$base/structural-realism/persian-v42-supported-emergence/actual_v42_supported_close_camera.py"
adapter="$base/structural-realism/persian-v42-birth-collar-render-source/exact_parent_aware_leaf_pose_instances.py"
renderer="$work/render_persian_v42_mature_root_fork.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
stem="$(printf '%s-f%04d' "$shot" "$frame")"
out="$clean/native-$stem-attempt1"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$plan" "$camera" "$adapter" "$renderer" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57' "$master" \
 '191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8' "$author" \
 '41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4' "$identity" \
 '7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2' "$keys" \
 'e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715' "$young" \
 '49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627' "$emergence" \
 '2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3' "$season" \
 "$plan_sha" "$plan" \
 '7dcb70cca5959d3aa9f4f698ade05819ecd8c2194a676000c455e273cc201286' "$camera" \
 '02019df15e96a6edf7774e0ed64874c3310b87cafae2f48a8c20ef328fe47e31' "$adapter" \
 'f5a1fbb0eb2e94cb98aa3605270d0a895b160a3801b050c8e8e550d8c97c6aad' "$renderer" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 /usr/bin/python3 -B - "$plan" "$shot" "$frame" <<'PY'
from pathlib import Path
import json,sys
p=json.loads(Path(sys.argv[1]).read_text());shot=sys.argv[2];f=int(sys.argv[3])
assert p['shot_id']==p['view']==shot and p['source_frames']==[f]
assert p['actual_geometry_detail']['occlusion_review_required']is False and p['camera']['resolution']==[768,768]
if shot=='major-union':assert p['actual_geometry_detail']['parent_axis_id']==0 and p['actual_geometry_detail']['child_axis_id']==246
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no mature root/fork still launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config" "$out/frames"
 cp -- "$camera" "$adapter" "$renderer" "$out/source/"
 printf '%s  %s\n' \
 '7dcb70cca5959d3aa9f4f698ade05819ecd8c2194a676000c455e273cc201286' "$out/source/actual_v42_supported_close_camera.py" \
 '02019df15e96a6edf7774e0ed64874c3310b87cafae2f48a8c20ef328fe47e31' "$out/source/exact_parent_aware_leaf_pose_instances.py" \
 'f5a1fbb0eb2e94cb98aa3605270d0a895b160a3801b050c8e8e550d8c97c6aad' "$out/source/render_persian_v42_mature_root_fork.py" | sha256sum --strict -c -
 trap 'date -u "+Persian V4.2 mature root/fork still lane released %FT%TZ"' EXIT
 date -u '+Persian V4.2 mature root/fork still lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/render_persian_v42_mature_root_fork.py" -- "$shot" "$frame" "$plan" "$plan_sha" "$out/frames"
 } >"$out/native-render.log" 2>&1
 test -s "$out/frames/$stem.png";test -s "$out/frames/$stem.json";test -s "$out/frames/$stem-exact-parent-aware-geometry.json"
 verify
 /usr/bin/python3 -B - "$out/frames" "$stem" "$frame" "$plan_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
f=Path(sys.argv[1]);stem=sys.argv[2];r=json.loads((f/(stem+'.json')).read_text())
g=f/(stem+'-exact-parent-aware-geometry.json');raw=f/(stem+'.png');q=json.loads(g.read_text())
def h(p):
 with p.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
assert r['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'and r['actual_camera_plan_sha256']==sys.argv[4]
assert r['native_source_frame']==int(sys.argv[3]) and r['raw_native_png_sha256']==h(raw) and r['geometry_proof_sha256']==h(g)
assert r['dimensions']==[768,768]and r['samples']==16 and r['native_denoising']=='OPENIMAGEDENOISE'and not r['source_scene_saved'] and not r['synthetic_interpolation']
assert q['all_source_leaves_retained']==3081and q['all_source_actors_retained']==5203 and q['source_actor_omissions']==0 and q['all_pose_and_geometry_checks_passed']
assert q['parent_aware_native_state_sha256']==q['parent_aware_native_post_state_sha256'] and q['parent_aware_native_before']['actual_tracked_count']==5183
assert q['actual_native_mature_root_fork_unchanged_after_leaf_equality']and q['actual_native_mature_root_fork_receipt']['actual_native_root_soil_BVH_at_render_source_frame']
assert len(q['actual_native_mature_root_fork_receipt']['actual_root_toes'])==6
PY
 sha256sum "$out/frames/$stem.png" "$out/frames/$stem.json" "$out/frames/$stem-exact-parent-aware-geometry.json"
) 9<>"$lock"
