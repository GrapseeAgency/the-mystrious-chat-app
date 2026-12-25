#!/bin/bash
# Future exact one current provisional Jac V3.1 matched native local root/fork macro still.
# Actual completed camera-only plan SHA and passing ray gate required, fresh output.
set -euo pipefail
umask 077
test "$#" -eq 3
shot="$1";frame="$2";plan_sha="$3"
case "$shot:$frame" in root-overview:510|root-bark:510|major-union-matched:510|major-union-matched:774) ;; *) exit 64;; esac
[[ "$plan_sha" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v31-supported-emergence-clean-native-source"
master="$clean/cerrado-jacaranda-native-v31-supported-emergence.blend";author="${master%.blend}.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v31-keys-attempt1/native-v31-keys-reopen.json"
young="$clean/independent-stock-v31-young-attempt1/native-v31-young-reopen.json"
emergence="$clean/independent-stock-v31-emergence-attempt1/native-v31-emergence-reopen.json"
season="$clean/independent-stock-v31-season-attempt1/native-v31-season-reopen.json"
plan="$clean/camera-plan-$shot-attempt1/actual-camera-plan.json"
arrays="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
renderer="$work/render_jac_v31_mature_close.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
stem="$(printf '%s-f%04d' "$shot" "$frame")";out="$clean/native-$stem-attempt1"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$plan" "$arrays" "$renderer" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb' "$master" \
 'f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e' "$author" \
 '3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb' "$identity" \
 '558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04' "$keys" \
 '9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932' "$young" \
 'a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde' "$emergence" \
 '6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d' "$season" \
 "$plan_sha" "$plan" \
 '1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849' "$arrays" \
 '92307e7f800720c5757da1fe27a728cc1487fd60199959acb39fbb0d4a60c421' "$renderer" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 /usr/bin/python3 -B - "$plan" "$shot" "$frame" <<'PY'
from pathlib import Path
import json,sys
q=json.loads(Path(sys.argv[1]).read_text());shot=sys.argv[2];f=int(sys.argv[3])
assert q['shot_id']==shot and q['source_master_sha256']=='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
assert q['source_frames']==([510,774]if shot=='major-union-matched'else [510]) and f in q['source_frames']
assert q['camera']['resolution']==[768,768]and q['camera']['dof']is False
if shot=='major-union-matched':assert q['parent_axis_id']==0 and q['child_axis_id']==7 and q['occlusion_review_required']is False
else:assert q['actual_geometry_detail']['occlusion_review_required']is False
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no matched Jac V3.1 local macro still launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config" "$out/frames"
 cp -- "$renderer" "$out/source/render_jac_v31_mature_close.py"
 printf '%s  %s\n' '92307e7f800720c5757da1fe27a728cc1487fd60199959acb39fbb0d4a60c421' "$out/source/render_jac_v31_mature_close.py" | sha256sum --strict -c -
 trap 'date -u "+Jac V3.1 matched macro still lane released %FT%TZ"' EXIT
 date -u '+Jac V3.1 matched macro still lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/render_jac_v31_mature_close.py" -- "$shot" "$frame" "$plan" "$plan_sha" "$arrays" "$out/frames"
 } >"$out/native-render.log" 2>&1
 test -s "$out/frames/$stem.png";test -s "$out/frames/$stem.json";test -s "$out/frames/$stem-exact-geometry.json"
 verify
 /usr/bin/python3 -B - "$out/frames" "$stem" "$shot" "$frame" "$plan_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);stem=sys.argv[2];r=json.loads((p/(stem+'.json')).read_text());g=p/(stem+'-exact-geometry.json');q=json.loads(g.read_text());raw=p/(stem+'.png')
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert r['source_master_sha256']=='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
assert r['shot_id']==sys.argv[3]and r['native_source_frame']==int(sys.argv[4])and r['actual_camera_plan_sha256']==sys.argv[5]
assert r['actual_geometry_receipt_sha256']==h(g)and r['raw_native_png_sha256']==h(raw)
assert r['native_source_objects_retained']==9914 and r['source_actor_omissions']==0 and not r['source_mesh_or_actor_assignments_changed']and not r['source_scene_modified_or_saved']
assert r['dimensions']==[768,768]and r['samples']==16 and r['native_denoising']=='OPENIMAGEDENOISE'
assert q['source_wood_axes']==802 and q['source_organs']==9092 and q['source_leaf_count']==6128 and q['actual_shared_leaf_mesh_count']==7
assert q['actual_stock_season_pose_counts_match']and q['maximum_actual_parent_gap_m']<.001 and q['maximum_actual_organ_seat_residual_m']<5.e-5
PY
 sha256sum "$out/frames/$stem.png" "$out/frames/$stem.json" "$out/frames/$stem-exact-geometry.json"
) 9<>"$lock"
